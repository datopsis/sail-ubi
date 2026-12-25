import importlib.util
import json
from pathlib import Path
import struct
import unittest
import sys
import tempfile
import zlib

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(ROOT / 'scripts'))
rustsec = load('rustsec', 'rustsec.py')


def finding(patched, name='runtime', informational=None):
    return {'advisory': {'id': 'RUSTSEC-2099-0001', 'title': 'Synthetic advisory',
                         'description': 'Synthetic remediation', 'url': None,
                         'informational': informational},
            'package': {'name': name, 'version': '1.0.0', 'source': 'registry+https://example.test'},
            'versions': {'patched': patched, 'unaffected': []}}


def report(row, warning=False):
    return {'vulnerabilities': {'list': [] if warning else [row]},
            'warnings': {'unmaintained': [row]} if warning else {}}


def elf(metadata):
    data = bytearray(64)
    data[:6] = b'\x7fELF\x02\x01'
    names = b'\0.shstrtab\0.dep-v0\0'
    compressed = zlib.compress(json.dumps(metadata).encode())
    data += names + compressed
    offset = len(data)
    struct.pack_into('<Q', data, 40, offset)
    struct.pack_into('<HHH', data, 58, 64, 3, 1)
    data += bytes(64)
    data += struct.pack('<IIQQQQIIQQ', 1, 3, 0, 0, 64, len(names), 0, 0, 1, 0)
    data += struct.pack('<IIQQQQIIQQ', 11, 1, 0, 0, 64 + len(names), len(compressed), 0, 0, 1, 0)
    return bytes(data)


class PolicyTests(unittest.TestCase):
    selected = [{'name': 'runtime', 'version': '1.0.0', 'source': 'registry+https://example.test'}]

    def test_fixable_blocks_all_types_without_severity_filter(self):
        for kind in (None, 'unsound', 'unmaintained', 'notice'):
            with self.subTest(kind=kind):
                rows = rustsec.classify(report(finding(['>=2.0'], informational=kind), warning=bool(kind)), self.selected)
                self.assertEqual(rows[0]['decision'], 'BLOCK')

    def test_no_patch_is_report_only_including_vulnerabilities(self):
        for kind in (None, 'unmaintained'):
            rows = rustsec.classify(report(finding([], informational=kind), warning=bool(kind)), self.selected)
            self.assertEqual(rows[0]['decision'], 'REPORT')
            self.assertTrue(rows[0]['shipped'])

    def test_build_only_and_unselected_report_even_if_fixable(self):
        for name in ('build-script', 'unselected-feature'):
            rows = rustsec.classify(report(finding(['>=2.0'], name=name)), self.selected,
                                    locked=[dict(self.selected[0], name=name)])
            self.assertEqual(rows[0]['decision'], 'REPORT')
            self.assertFalse(rows[0]['shipped'])

    def test_missing_or_malformed_patch_data_fails_closed(self):
        for patched in (None, '>=2', [None], ['']):
            with self.assertRaises(ValueError):
                rustsec.classify(report(finding(patched)), self.selected)
        row = finding([])
        del row['versions']
        with self.assertRaises(KeyError):
            rustsec.classify(report(row), self.selected)

    def test_verified_upstream_only_reports_and_wrong_identity_blocks(self):
        for kind in (None, 'unsound', 'unmaintained'):
            full = report(finding(['>=2'], informational=kind), warning=bool(kind))
            row, = rustsec.classify(full, self.selected, upstream=self.selected)
            self.assertEqual(row['decision'], 'REPORT')
            self.assertTrue(row['upstream_only'])
            row, = rustsec.classify(full, self.selected)
            self.assertEqual(row['decision'], 'BLOCK')
        with self.assertRaises(ValueError):
            rustsec.classify(full, self.selected, upstream=[dict(self.selected[0], version='2')])

    def test_unknown_identity_blocks_even_without_patch(self):
        for patched in ([], ['>=2']):
            row, = rustsec.classify(report(finding(patched, name='unknown')), self.selected)
            self.assertEqual(row['decision'], 'BLOCK')
            self.assertIn('unclassifiable', row['reason'])

    def test_both_arch_report_and_badge_drift(self):
        rows = rustsec.classify(report(finding(['>=2'])), self.selected, upstream=self.selected)
        base = dict(upstream_commit='a' * 40, cargo_lock_sha256='b' * 64,
                    database_commit='c' * 40, inventory_method='verified test', findings=rows)
        summaries = [dict(base, architecture=arch) for arch in ('amd64', 'arm64')]
        with tempfile.TemporaryDirectory() as temp:
            report_path, readme = Path(temp) / 'report.md', Path(temp) / 'README.md'
            report_path.write_text(rustsec.render_report(summaries))
            readme.write_text(rustsec.badge(1))
            for summary in summaries:
                rustsec.check_committed_report(summary, report_path, readme)
            readme.write_text(rustsec.badge(0))
            with self.assertRaises(ValueError):
                rustsec.check_committed_report(summaries[0], report_path, readme)
            readme.write_text(rustsec.badge(1) + rustsec.badge(0))
            with self.assertRaises(ValueError):
                rustsec.check_committed_report(summaries[0], report_path, readme)
            readme.write_text(rustsec.badge(1))
            report_path.write_text(report_path.read_text().replace('>=2', '>=3'))
            with self.assertRaises(ValueError):
                rustsec.check_committed_report(summaries[0], report_path, readme)
            with self.assertRaises(ValueError):
                rustsec.render_report([summaries[0]])


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.metadata = {'format': 2, 'packages': [
            {'name': 'sail-python', 'version': '1.0.0', 'source': 'local', 'root': True},
            {'name': 'runtime', 'version': '1.0.0', 'source': 'crates.io'},
            {'name': 'macro', 'version': '1.0.0', 'source': 'registry', 'kind': 'build'}]}
        self.lock = {'package': [dict(p, source='registry+https://example.test') if p['name'] != 'sail-python'
                                 else {'name': 'sail-python', 'version': '1.0.0'} for p in self.metadata['packages']]}

    def test_reads_embedded_data_and_excludes_build_kind(self):
        metadata = rustsec.inventory(elf(self.metadata))
        selected = rustsec.shipped_packages(metadata, self.lock)
        self.assertEqual([p['name'] for p in selected], ['sail-python', 'runtime'])

    def test_missing_or_old_inventory_rejected_no_heuristic_fallback(self):
        with self.assertRaises(ValueError):
            rustsec.inventory(b'not an ELF')
        self.metadata['format'] = 0
        with self.assertRaises(ValueError):
            rustsec.inventory(elf(self.metadata))

    def test_truncated_elf_fails_closed(self):
        with self.assertRaises(ValueError):
            rustsec.inventory(elf(self.metadata)[:-1])

    def test_lock_missing_ambiguous_or_wrong_source_rejected(self):
        for packages in (self.lock['package'][:-1], self.lock['package'] * 2,
                         [dict(p, source='git+https://example.test') for p in self.lock['package']]):
            with self.assertRaises(ValueError):
                rustsec.shipped_packages(self.metadata, {'package': packages})


class GraphTests(unittest.TestCase):
    def test_excludes_build_scripts_proc_macros_and_their_dependencies(self):
        kinds = ['cdylib', 'lib', 'proc-macro', 'custom-build', 'lib', 'lib']
        units = [dict(pkg_id=str(i), target=dict(name='sail_python' if i == 0 else str(i), kind=[kind]),
                      mode='build', dependencies=[]) for i, kind in enumerate(kinds)]
        units[0]['dependencies'] = [dict(index=i) for i in (1, 2, 3)]
        units[2]['dependencies'] = [dict(index=4)]
        units[3]['dependencies'] = [dict(index=5)]
        metadata = {'packages': [dict(id=str(i), name=str(i), version='1', source=None) for i in range(6)]}
        graph = dict(version=1, units=units, roots=[0])
        self.assertEqual(rustsec.runtime_packages(graph, metadata), {('0', '1', None), ('1', '1', None)})
        shipped, other = rustsec.partition_lock({'package': metadata['packages']},
                                               rustsec.runtime_packages(graph, metadata))
        self.assertEqual(len(shipped), 2)
        self.assertEqual(len(other), 4)
        with self.assertRaises(ValueError):
            rustsec.partition_lock({'package': []}, {('missing', '1', None)})
        graph['roots'] = []
        with self.assertRaises(ValueError):
            rustsec.runtime_packages(graph, metadata)

    def test_absent_section_selects_fallback_but_bad_section_fails(self):
        data = elf({'format': 2, 'packages': []}).replace(b'.dep-v0', b'.other0')
        self.assertIsNone(rustsec.inventory(data))
        with self.assertRaises(ValueError):
            rustsec.inventory(elf({'format': 2, 'packages': []}))
