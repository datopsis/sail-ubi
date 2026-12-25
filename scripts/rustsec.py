#!/usr/bin/env python3
"""Audit the shipped ELF inventory and full unchanged lock; enforce upstream ownership and report freshness."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tarfile
import tempfile
import tomllib
import os
import zipfile
import urllib.parse

from download import download
from locklib import read_lock, verify
import zlib

ROOT = Path(__file__).resolve().parents[1]


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def inventory(data):
    if data[:6] != b'\x7fELF\x02\x01':
        raise ValueError('Expected little-endian ELF64')
    offset = struct.unpack_from('<Q', data, 40)[0]
    size, count, strings = struct.unpack_from('<HHH', data, 58)
    if size != 64 or not 0 < strings < count or offset + size * count > len(data):
        raise ValueError('Invalid ELF section table')
    sections = [struct.unpack_from('<IIQQQQIIQQ', data, offset + i * size) for i in range(count)]
    for section in sections:
        if section[1] != 8 and section[4] + section[5] > len(data):  # SHT_NOBITS has no file data.
            raise ValueError('Truncated ELF section')
    table = sections[strings]
    names = data[table[4]:table[4] + table[5]]
    matches = [s for s in sections if names[s[0]:].split(b'\0', 1)[0] == b'.dep-v0']
    if not matches:
        return None
    if len(matches) != 1:
        raise ValueError('Duplicate cargo-auditable section')
    section = matches[0]
    decoder = zlib.decompressobj()
    decoded = decoder.decompress(data[section[4]:section[4] + section[5]], 8 * 1024 * 1024)
    if not decoder.eof or decoder.unused_data:
        raise ValueError('Invalid/oversized cargo-auditable data')
    obj = json.loads(decoded)
    packages = obj['packages']
    if obj.get('format', 0) < 2:
        raise ValueError('Inventory must distinguish proc macros from runtime dependencies (format >=2)')
    if not packages or sum(bool(p.get('root')) for p in packages) != 1:
        raise ValueError('Inventory must identify one root binary')
    if any(not p['name'] or not p['version'] or p.get('kind', 'runtime') not in ('runtime', 'build')
           for p in packages):
        raise ValueError('Invalid package identity/kind')
    root, = [p for p in packages if p.get('root')]
    if root['name'] != 'sail-python' or root.get('kind', 'runtime') != 'runtime':
        raise ValueError('Expected the Sail Python runtime root')
    return obj


def shipped_packages(metadata, lock):
    selected = []
    for package in metadata['packages']:
        matches = [p for p in lock['package'] if (p['name'], p['version']) ==
                   (package['name'], package['version'])]
        # Auditable omits registry URLs and git commits: ambiguity fails closed.
        if len(matches) != 1:
            raise ValueError(f'Embedded package absent/ambiguous in exact Cargo.lock: {package}')
        match = matches[0]
        source = match.get('source', '')
        expected = 'git' if source.startswith('git+') else 'registry' if source else 'local'
        actual = package['source']
        if (actual if actual != 'crates.io' else 'registry') != expected:
            raise ValueError('Embedded package source disagrees with Cargo.lock')
        if package.get('kind', 'runtime') == 'runtime':
            selected.append(match)
    return selected


def write_lock(path, packages):
    lines = ['# Generated audit inventory, never a build input', 'version = 4', '']
    for package in packages:
        lines.append('[[package]]')
        for key in ('name', 'version', 'source', 'checksum'):
            if key in package:
                lines.append(f'{key} = {json.dumps(package[key])}')
        lines.append('')
    path.write_text('\n'.join(lines), encoding='utf-8')


def findings(report):
    rows = list(report['vulnerabilities']['list'])
    for kind, values in report['warnings'].items():
        for value in values:
            rows.append({**value, 'warning_kind': kind})
    result = []
    for row in rows:
        advisory = row['advisory']
        patched = row['versions']['patched']
        if not advisory['id'].startswith('RUSTSEC-') or not isinstance(patched, list):
            raise ValueError('Malformed advisory/patch data')
        if any(not isinstance(p, str) or not p for p in patched):
            raise ValueError('Malformed patched version requirement')
        result.append(dict(id=advisory['id'], name=row['package']['name'],
                           version=row['package']['version'], source=row['package'].get('source'),
                           patched=sorted(patched), kind=advisory.get('informational') or 'vulnerability',
                           title=advisory['title'], description=advisory['description'],
                           url=advisory.get('url'), cvss=advisory.get('cvss'),
                           aliases=sorted(advisory.get('aliases', []))))
    return result


def classify(full, shipped, upstream=(), locked=()):
    selected = {(p['name'], p['version'], p.get('source')) for p in shipped}
    upstream = {(p['name'], p['version'], p.get('source')) for p in upstream}
    known = {(p['name'], p['version'], p.get('source')) for p in locked} | selected
    if not upstream <= selected:
        raise ValueError('Upstream identities must be shipped inventory members')
    result = []
    for finding in findings(full):
        runtime = (finding['name'], finding['version'], finding['source']) in selected
        identity = (finding['name'], finding['version'], finding['source'])
        owned = identity in upstream
        unknown = identity not in known
        result.append({**finding, 'shipped': runtime, 'upstream_only': runtime and owned,
                       'decision': 'BLOCK' if unknown or (runtime and finding['patched'] and not owned) else 'REPORT',
                       'reason': 'unclassifiable: identity absent from verified lock' if unknown else
                                 'upstream-only with patch' if runtime and finding['patched'] and owned else
                                 'shipped with patch' if runtime and finding['patched'] else
                                 'shipped without patch' if runtime else 'build-only or unselected'})
    return sorted(result, key=lambda r: (r['id'], r['name'], r['version'], r['source'] or ''))



TRACKER = 'https://github.com/datopsis/sail-ubi/issues/9'
REPORT_HEADER = ('# Upstream RustSec advisories\n\n'
                 'Owner decision: 2026-12-14. Our-fixable findings block; only crates from the\n'
                 'hash-verified, unmodified Sail release lock qualify as upstream-only.\n'
                 'No-patch findings remain report-only under the 2026-11-27 policy.\n'
                 'Counts exclude no-patch and build-only/unselected findings.\n\n'
                 f'Tracking: [RustSec issue #9]({TRACKER}).\n\n'
                 'Generated from both native CI artifacts. Each native gate compares its entire\n'
                 'section and the README badge against fresh audit results.\n\n')


def upstream_rows(summary):
    return [r for r in summary['findings'] if r.get('upstream_only') and r['patched']]


def upstream_section(summary):
    rows = upstream_rows(summary)
    lines = [f"## {summary['architecture']}", '',
             f"Sail release commit: `{summary['upstream_commit']}`.",
             f"Cargo.lock SHA-256: `{summary['cargo_lock_sha256']}`.",
             f"RustSec database: `{summary['database_commit']}`.",
             f"Inventory: {summary['inventory_method']}.",
             f"Upstream advisories: {len({r['id'] for r in rows})}", '',
             '| Advisory | Crate | Shipped | Patched | CVSS / aliases | Upstream tracking |',
             '| --- | --- | --- | --- | --- | --- |']
    for row in rows:
        values = [f"[{row['id']}](https://rustsec.org/advisories/{row['id']}.html)",
                  row['name'], row['version'], ', '.join(row['patched']),
                  (row.get('cvss') or 'not assigned') + '; ' + (', '.join(row.get('aliases', [])) or 'no aliases'),
                  row.get('url') or 'none recorded in RustSec']
        lines.append('| ' + ' | '.join(str(v).replace('|', '&#124;').replace('\n', ' ') for v in values) + ' |')
    return '\n'.join(lines) + '\n'


def badge(count):
    color = 'orange' if count else 'green'
    return f'[![upstream advisories: {count}](https://img.shields.io/badge/upstream_advisories-{count}-{color})](docs/RUSTSEC-UPSTREAM.md)'


def render_report(summaries):
    if sorted(s['architecture'] for s in summaries) != ['amd64', 'arm64']:
        raise ValueError('Exactly both native CI summaries required')
    return REPORT_HEADER + '\n'.join(upstream_section(s) for s in sorted(summaries, key=lambda s: s['architecture']))


def check_committed_report(summary, report=None, readme=None):
    report = ROOT / 'docs/RUSTSEC-UPSTREAM.md' if report is None else report
    readme = ROOT / 'README.md' if readme is None else readme
    text = report.read_text()
    if not text.startswith(REPORT_HEADER):
        raise ValueError('Upstream report header drift')
    sections = text[len(REPORT_HEADER):].split('\n## ')
    sections = [sections[0]] + ['## ' + part for part in sections[1:]]
    if len(sections) != 2 or [s.splitlines()[0] for s in sections] != ['## amd64', '## arm64']:
        raise ValueError('Both native upstream report sections required')
    index = ('amd64', 'arm64').index(summary['architecture'])
    if sections[index].rstrip() != upstream_section(summary).rstrip():
        raise ValueError('Upstream RustSec report drift: commit current CI upstream.md for this architecture')
    # Badge counts the union of advisory IDs across the two architecture sections.
    import re
    count = len(set(re.findall(r'\[(RUSTSEC-[0-9]{4}-[0-9]+)\]', text)))
    badges = re.findall(r'\[!\[upstream advisories:.*?\]\(.*?\)\]\(.*?\)', readme.read_text())
    if badges != [badge(count)]:
        raise ValueError('Upstream RustSec README badge count/color drift')


def markdown(summary):
    lines = ['## Shipped Sail RustSec audit', '',
             f"Binary SHA-256: `{summary['binary_sha256']}`.",
             f"Advisory database: `{summary['database_commit']}`.",
             'Our-fixable shipped advisories block; verified upstream-only crates are reported.',
             'No-patch, build-only and unselected advisories are report-only. No ignore lists.', '']
    for row in summary['findings']:
        patched = ', '.join(row['patched']) or 'none'
        lines.append(f"- **{row['decision']}** {row['id']}: {row['name']} {row['version']} "
                     f"({row['kind']}; {row['reason']}; patched: {patched}). {row['title']}")
    if not summary['findings']:
        lines.append('No RustSec advisories found.')
    return '\n'.join(lines) + '\n'


def audit(tool, lock, database, output):
    command = [str(tool), 'audit', '--file', str(lock), '--db', str(database),
               '--no-fetch', '--no-yanked', '--deny', 'warnings', '--json']
    result = subprocess.run(command, text=True, capture_output=True, cwd=output.parent)
    output.write_text(result.stdout, encoding='utf-8')
    output.with_suffix('.stderr.txt').write_text(result.stderr, encoding='utf-8')
    report = json.loads(result.stdout)
    rows = findings(report)
    if result.returncode not in (0, 1) or bool(rows) != (result.returncode == 1):
        raise ValueError('cargo-audit status/report disagreement or execution error')
    return report



def canonical_source(source):
    # Cargo.lock escapes '/' in git tag queries; metadata can leave it literal.
    # Normalize only the query encoding, preserving repository and commit SHA.
    if source and source.startswith("git+"):
        url = urllib.parse.urlsplit(source)
        query = urllib.parse.urlencode(urllib.parse.parse_qsl(url.query, strict_parsing=True))
        return urllib.parse.urlunsplit(url._replace(query=query))
    return source


def runtime_packages(graph, metadata):
    """Follow target library edges, stopping at build scripts and proc macros.

    Cargo's unit graph has already resolved features, platform predicates and
    resolver-v2 host/target separation for the exact build command. Unlike a
    Cargo.lock walk, it does not guess optional dependencies or feature unions.
    """
    if graph["version"] != 1:
        raise ValueError("Unsupported Cargo unit graph version")
    units = graph["units"]
    roots = [i for i in graph["roots"]
             if units[i]["target"]["name"] == "sail_python"
             and units[i]["target"]["kind"] == ["cdylib"]]
    if len(roots) != 1:
        raise ValueError("Expected exactly one shipped Sail extension")
    packages = {p["id"]: p for p in metadata["packages"]}
    selected, seen, pending = set(), set(), roots[:]
    while pending:
        index = pending.pop()
        if index in seen:
            continue
        seen.add(index)
        unit = units[index]
        if set(unit["target"]["kind"]) & {"custom-build", "proc-macro"}:
            continue
        if unit["mode"] != "build":
            raise ValueError(f"Unexpected runtime compilation mode: {unit['mode']}")
        package = packages[unit["pkg_id"]]  # Missing identities fail closed.
        selected.add((package["name"], package["version"], canonical_source(package["source"])))
        pending.extend(d["index"] for d in unit["dependencies"])
    if len(selected) < 2:
        raise ValueError("Empty or incomplete runtime dependency graph")
    return selected


def partition_lock(lock, selected):
    shipped, other = [], []
    remaining = set(selected)
    for package in lock["package"]:
        key = (package["name"], package["version"], canonical_source(package.get("source")))
        (shipped if key in selected else other).append(package)
        remaining.discard(key)
    if remaining:
        raise ValueError(f"Resolved packages absent from exact lock: {remaining}")
    return shipped, other


def checkout(repo, commit, path):
    if len(commit) != 40 or any(c not in '0123456789abcdef' for c in commit):
        raise ValueError('Expected immutable Git commit')
    subprocess.run(['git', 'init', '-q', str(path)], check=True)
    subprocess.run(['git', '-C', str(path), 'fetch', '--depth=1',
                    'https://github.com/' + repo + '.git', commit], check=True)
    subprocess.run(['git', '-C', str(path), 'checkout', '--detach', 'FETCH_HEAD'], check=True)
    actual = subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'], text=True).strip()
    if actual != commit:
        raise ValueError('Git commit mismatch')


def run(command, source, output, env=None):
    result = subprocess.run(command, cwd=source, env=env, text=True, capture_output=True)
    output.write_text(result.stdout)
    output.with_suffix('.stderr.txt').write_text(result.stderr)
    if result.returncode:
        raise ValueError(f'{command} failed: {result.stderr}')
    return json.loads(result.stdout)


def scan(architecture, output):
    output.mkdir(parents=True, exist_ok=True)
    output = output.resolve()
    (output / 'summary.json').unlink(missing_ok=True)
    lock = read_lock('sail.lock.json')
    policy = read_lock('cargo-audit.lock.json')
    bundle = ROOT / '.artifact-bundle' / architecture
    wheel_pin = lock['architectures'][architecture]['wheel']
    wheel = bundle / 'wheel' / wheel_pin['filename']
    verify(wheel, wheel_pin)
    data = (bundle / 'source/Cargo.lock').read_bytes()
    verify(bundle / 'source/Cargo.lock', lock['source']['Cargo.lock'])
    (output / 'full.Cargo.lock').write_bytes(data)
    # Copy the actual installed ELF out of the final image, without running it.
    cid = subprocess.check_output(['docker', 'create', os.environ['IMAGE']], text=True).strip()
    if not cid or len(cid) != 64 or any(c not in '0123456789abcdef' for c in cid):
        raise ValueError('Invalid container ID')
    try:
        subprocess.run(['docker', 'cp', cid + ':/opt/sail/python/pysail', str(output / 'pysail')], check=True)
    finally:
        subprocess.run(['docker', 'rm', cid], check=True)
    with zipfile.ZipFile(wheel) as archive:
        member, = [n for n in archive.namelist() if n.startswith('pysail/_native.') and n.endswith('.so')]
        binary = output / member
        if binary.read_bytes() != archive.read(member):
            raise ValueError('Shipped ELF differs from verified release wheel')
    metadata = inventory(binary.read_bytes())
    full_lock = tomllib.loads(data.decode())
    with tempfile.TemporaryDirectory(prefix='sail-rustsec-') as temp:
        temp = Path(temp)
        if metadata is not None:
            method = 'embedded .dep-v0 (cargo-auditable format >=2)'
            write_json(output / 'cargo-auditable.json', metadata)
            selected = shipped_packages(metadata, full_lock)
        else:
            method = 'exact upstream release Cargo.lock plus release wheel build unit graph; source-derived, not binary attestation'
            source = temp / 'source'
            checkout('lakehq/sail', lock['commit'], source)
            if (source / 'Cargo.lock').read_bytes() != data:
                raise ValueError('Release source and verified Cargo.lock disagree')
            manifest = tomllib.loads((source / 'pyproject.toml').read_text())['tool']['maturin']
            if manifest['manifest-path'] != 'crates/sail-python/Cargo.toml':
                raise ValueError('Unexpected upstream wheel manifest')
            toolchain = policy['resolver_toolchain']
            subprocess.run(['rustup', 'toolchain', 'install', toolchain, '--profile', 'minimal'], check=True)
            target = {'amd64': 'x86_64', 'arm64': 'aarch64'}[architecture] + '-unknown-linux-gnu'
            command = ['cargo', '+' + toolchain, 'build', '--locked', '--release', '--lib',
                       '--manifest-path', manifest['manifest-path'], '--features', ','.join(manifest['features']),
                       '--target', target, '-Z', 'unstable-options', '--unit-graph']
            # Enables graph output on the pinned stable resolver; no crates are compiled.
            env = dict(os.environ, RUSTC_BOOTSTRAP='1')
            graph = run(command, source, output / 'unit-graph.json', env)
            packages = run(['cargo', '+' + toolchain, 'metadata', '--locked', '--format-version', '1',
                            '--filter-platform', target, '--manifest-path', manifest['manifest-path'],
                            '--features', ','.join(manifest['features'])],
                           source, output / 'metadata.json', env)
            keys = runtime_packages(graph, packages)
            selected, _ = partition_lock(full_lock, keys)
            if (source / 'Cargo.lock').read_bytes() != data:
                raise ValueError('Cargo changed upstream lock')
            write_json(output / 'resolution.json', dict(command=command, toolchain=toolchain,
                                                       upstream_maturin=manifest))
        if len(selected) < 2:
            raise ValueError('Incomplete shipped inventory')
        write_lock(output / 'shipped.Cargo.lock', selected)
        pin = policy['archives'][architecture]
        download(pin, temp / 'audit.tgz')
        with tarfile.open(temp / 'audit.tgz') as archive:
            member, = [m for m in archive.getmembers() if m.isfile() and m.name.endswith('/cargo-audit')]
            tool = temp / 'cargo-audit'
            tool.write_bytes(archive.extractfile(member).read())
            tool.chmod(0o755)
        version = subprocess.check_output([str(tool), '--version'], text=True).strip()
        if version != 'cargo-audit ' + policy['version']:
            raise ValueError('Unexpected cargo-audit version')
        database = temp / 'advisory-db'
        checkout('RustSec/advisory-db', policy['database_commit'], database)
        full = audit(tool, output / 'full.Cargo.lock', database, output / 'full.json')
        runtime = audit(tool, output / 'shipped.Cargo.lock', database, output / 'shipped.json')
        rows = classify(full, selected, upstream=selected, locked=full_lock['package'])
        if [r for r in rows if r['shipped']] != classify(runtime, selected, upstream=selected, locked=full_lock['package']):
            raise ValueError('Full-lock and shipped audit disagree')
    summary = dict(architecture=architecture, inventory_method=method,
                   binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                   cargo_lock_sha256=hashlib.sha256(data).hexdigest(), upstream_commit=lock['commit'],
                   tool_version=version, tool_archive_sha256=pin['sha256'],
                   database_commit=policy['database_commit'], shipped_package_count=len(selected), findings=rows)
    write_json(output / 'summary.json', summary)
    (output / 'upstream.md').write_text(upstream_section(summary), encoding='utf-8')
    text = markdown(summary) + '\nInventory method: ' + method + '\n'
    (output / 'summary.md').write_text(text)
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as stream:
            stream.write(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('scan', 'gate', 'render'))
    parser.add_argument('architecture', nargs='?', choices=('amd64', 'arm64'))
    parser.add_argument('--reports', type=Path, help='Downloaded native CI artifact directory (render only)')
    args = parser.parse_args()
    if args.mode == 'render':
        if args.architecture or args.reports is None:
            parser.error('render requires --reports and no architecture')
        summaries = [json.loads(p.read_text()) for p in args.reports.glob('*/rustsec/summary.json')]
        report = render_report(summaries)
        (ROOT / 'docs/RUSTSEC-UPSTREAM.md').write_text(report, encoding='utf-8')
        count = len({r['id'] for s in summaries for r in upstream_rows(s)})
        print(badge(count))
        return 0
    if args.architecture is None or args.reports is not None:
        parser.error('scan/gate require an architecture and no --reports')
    output = ROOT / 'evidence' / 'rustsec'
    if args.mode == 'scan':
        scan(args.architecture, output)
        return 0
    summary = json.loads((output / 'summary.json').read_text())
    if summary['architecture'] != args.architecture or not summary['shipped_package_count']:
        raise ValueError('Missing/wrong audit coverage')
    check_committed_report(summary)
    return int(any(r['decision'] == 'BLOCK' for r in summary['findings']))


if __name__ == '__main__':
    raise SystemExit(main())
