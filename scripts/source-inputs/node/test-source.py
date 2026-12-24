#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Exercise the real Node.js owner against a caller-selected archive and SDK."""
import argparse
import re
from pathlib import Path
import subprocess
import sys
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
for name in ('sdk-source', 'git', 'patch', 'archive', 'work-dir', 'pkgsrc-root'):
    parser.add_argument('--' + name, type=Path, required=True)
args = parser.parse_args()
owner = Path(__file__).with_name('source.py')
base = [sys.executable, '-B', str(owner), '--sdk-source', str(args.sdk_source), '--git', str(args.git)]
with tempfile.TemporaryDirectory(dir=args.work_dir) as directory:
    root = Path(directory) / 'prepared'
    exported = args.pkgsrc_root
    def run(*words, success=True):
        result = subprocess.run([*base, *map(str, words)], capture_output=True, text=True)
        if (result.returncode == 0) != success:
            raise AssertionError(result.stderr)
        return result
    run('prepare', '--archive', args.archive, '--patch', args.patch, '--output', root, '--pkgsrc-root', exported)
    run('verify-source', '--source', root, '--pkgsrc-root', exported)
    assert (root / 'src/node.cc').is_file()
    assert (root / 'src/node_version.h').is_file()
    # GN rejects repeated declarations even when an embedder overrides the defaults.
    gn = (root / 'node.gni').read_text()
    for arg in ('node_v8_path', 'node_openssl_path'):
        assert len(re.findall(rf'^\s*{arg}\s*=(?!=)', gn, re.M)) == 1, arg
    run('prepare', '--archive', args.archive, '--patch', args.patch, '--output', root, '--pkgsrc-root', exported, success=False)
    (root / 'unexpected').write_text('changed\n')
    assert 'payload changed' in run('verify-source', '--source', root, '--pkgsrc-root', exported, success=False).stderr
    (root / 'unexpected').unlink()
    run('verify-source', '--source', root, '--pkgsrc-root', exported)
print('Node.js common prepared source: PASS')
