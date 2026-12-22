# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Read the ordered stage records from cross-bulk."""

MAX_BYTES = 16 * 1024 * 1024


def lock_rows(data):
    if not data or len(data) > MAX_BYTES or not data.endswith(b'\n'):
        raise ValueError('empty, oversized or incomplete stage lock list')
    if b'\r' in data or b'\0' in data:
        raise ValueError('invalid stage lock character')
    rows = []
    for line in data.decode('utf-8').split('\n')[:-1]:
        fields = line.split('\t')
        if len(fields) != 4 or not all(fields):
            raise ValueError('expected a stage root, work directory, package node and archive')
        root, work, node, archive = fields
        if not root.startswith('/') or not work.startswith('/'):
            raise ValueError('stage paths must be absolute')
        if archive != '-' and not archive.startswith('/'):
            raise ValueError('stage archive must be absolute or -')
        rows.append((root, work, node, archive))
    return rows
