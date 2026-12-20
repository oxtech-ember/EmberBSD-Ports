#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Remove the pkgsrc buildlink path from installed native QtTools metadata."""
import re
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: native-prl.py QT_ROOT WRKDIR PREFIX')
    root, work, prefix = map(Path, sys.argv[1:])
    if not all(path.is_absolute() for path in (root, work, prefix)):
        raise SystemExit('paths must be absolute')
    lib = root / 'lib'
    if not lib.is_dir() or lib.is_symlink():
        raise SystemExit('missing Qt library directory')
    buildlink = str(work / '.buildlink')
    pattern = re.compile(r'(?P<lead>(?<![A-Za-z0-9_./+-])(?:-L)?)'
                         + re.escape(buildlink) + r'(?=/|["\s)]|$)')
    for path in lib.glob('*.prl'):
        if path.is_symlink() or not path.is_file():
            continue
        original = path.read_text(encoding='utf-8')
        updated = pattern.sub(lambda match: match.group('lead') + str(prefix), original)
        if updated != original:
            path.write_text(updated, encoding='utf-8')


if __name__ == '__main__':
    main()
