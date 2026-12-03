#!/usr/bin/env python3
"""Propose a new RustSec snapshot. Never changes policy or pushes the result."""
import json
import subprocess
from pathlib import Path

path = Path('artifacts/cargo-audit.lock.json')
lock = json.loads(path.read_text())
lock['database_commit'] = subprocess.check_output(
    ['gh', 'api', 'repos/RustSec/advisory-db/commits/HEAD', '--jq', '.sha'], text=True).strip()
path.write_text(json.dumps(lock, indent=2) + '\n')
print('Proposed RustSec DB pin; review the advisory changes and native CI reports in a PR.')
