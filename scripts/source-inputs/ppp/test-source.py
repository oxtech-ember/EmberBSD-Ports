#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Exercise the real ppp owner against a caller-selected archive and SDK."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
for name in ('sdk-source', 'git', 'patch', 'archive', 'work-dir', 'pkgsrc-export'):
    parser.add_argument('--' + name, type=Path, required=True)
args = parser.parse_args()
owner = Path(__file__).with_name('source.py')
base = [sys.executable, '-B', str(owner), '--sdk-source', str(args.sdk_source), '--git', str(args.git)]
with tempfile.TemporaryDirectory(dir=args.work_dir) as directory:
    root = Path(directory) / 'prepared'
    def run(*words, success=True):
        result = subprocess.run([*base, *map(str, words), '--pkgsrc-export', str(args.pkgsrc_export)], capture_output=True, text=True)
        if (result.returncode == 0) != success:
            raise AssertionError(result.stderr)
        return result
    run('prepare', '--archive', args.archive, '--patch', args.patch, '--output', root)
    run('verify-source', '--source', root, '--patch', args.patch)
    assert (root / 'pppd/pppd.h').is_file()
    assert (root / 'pppd/sys-bsd.c').is_file()
    for name in ('tdb.h', 'tdb.c', 'spinlock.h', 'spinlock.c'):
        assert not (root / 'pppd' / name).exists()
    run('prepare', '--archive', args.archive, '--patch', args.patch, '--output', root, success=False)
    invalid = Path(directory) / args.archive.name
    invalid.write_bytes(args.archive.read_bytes() + b'changed')
    assert 'checksum' in run('prepare', '--archive', invalid, '--patch', args.patch,
                             '--output', Path(directory) / 'invalid', success=False).stderr
    (root / 'unexpected').write_text('changed\n')
    assert 'payload changed' in run('verify-source', '--source', root, '--patch', args.patch, success=False).stderr
    (root / 'unexpected').unlink()
    run('verify-source', '--source', root, '--patch', args.patch)
print('ppp common prepared source: PASS')
