#!/usr/bin/env python3
"""Install checksum-pinned scanner binaries in .tools without executing an installer."""
import json
import platform
import tarfile
from pathlib import Path

from download import download

arch = {'x86_64': 'amd64', 'aarch64': 'arm64'}[platform.machine()]
Path('.tools').mkdir(exist_ok=True)
for name, tool in json.loads(Path('.github/tools.lock.json').read_text()).items():
    entry = tool['architectures'][arch]
    archive_path = Path('.tools') / (name + '.tar.gz')
    download(entry, archive_path)
    with tarfile.open(archive_path) as archive:
        member = archive.getmember(name)
        if not member.isfile():
            raise ValueError('tool is not a regular file')
        path = Path('.tools') / name
        path.write_bytes(archive.extractfile(member).read())
        path.chmod(0o755)
    archive_path.unlink()
