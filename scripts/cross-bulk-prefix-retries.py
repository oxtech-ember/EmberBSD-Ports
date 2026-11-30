#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Select deferred package installs whose package database accepts a writer."""
from pathlib import Path
import sys


def main(sdk_source, run):
    sys.path.insert(0, str(sdk_source / 'src'))
    from emberbsd_sdk import prefix_lock
    from emberbsd_sdk.errors import SDKError

    writable = {}
    for line in (run / 'status').read_text().splitlines():
        node, status = line.split()
        if status != 'deferred':
            continue
        worker = node.replace('/', '_')
        database = Path((run / (worker + '.pkg-add.busy')).read_text().rstrip('\n'))
        if not database.is_absolute():
            raise ValueError(f'{node}: expected an absolute package database')
        if database not in writable:
            try:
                with prefix_lock.writing(database):
                    pass
            except SDKError:
                # The normal pkg_add writer also reports this as EX_TEMPFAIL.
                writable[database] = False
            else:
                writable[database] = True
        if writable[database]:
            print(node, 'retry')
    return 0 if all(writable.values()) else 75


if __name__ == '__main__':
    try:
        sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
    except (OSError, ValueError) as error:
        sys.exit(f'cross-bulk prefix retry: {error}')
