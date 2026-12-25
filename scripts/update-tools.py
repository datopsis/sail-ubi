#!/usr/bin/env python3
"""Propose exact CI scanner archives and independently record their bytes."""
import hashlib
import json
import subprocess
import tempfile
import urllib.error
from pathlib import Path

from download import download, read_url

lock = {}
for name, repo in [('trivy', 'aquasecurity/trivy'), ('grype', 'anchore/grype'), ('syft', 'anchore/syft')]:
    try:
        release = json.loads(read_url(f'https://api.github.com/repos/{repo}/releases/latest'))
    except urllib.error.HTTPError as error:
        if error.code not in (403, 429):
            raise
        release = json.loads(subprocess.check_output(['gh', 'api', f'repos/{repo}/releases/latest']))
    version = release['tag_name'].removeprefix('v')
    lock[name] = {'version': version, 'architectures': {}}
    for arch in ['amd64', 'arm64']:
        suffix = {'amd64': 'Linux-64bit', 'arm64': 'Linux-ARM64'}[arch] if name == 'trivy' else 'linux_' + arch
        filename = f'{name}_{version}_{suffix}.tar.gz'
        asset = next(a for a in release['assets'] if a['name'] == filename)
        url = asset['browser_download_url']
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / filename
            download(dict(url=url, size=asset['size'], sha256=asset['digest'].removeprefix('sha256:')), path)
            data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if asset.get('digest') and asset['digest'] != 'sha256:' + digest:
            raise ValueError('GitHub asset digest mismatch')
        lock[name]['architectures'][arch] = {'url': url, 'sha256': digest, 'size': len(data)}
        print(name, version, arch, flush=True)
Path('.github/tools.lock.json').write_text(json.dumps(lock, indent=2) + '\n')
