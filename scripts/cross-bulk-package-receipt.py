#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Record a completed archive before the build installs it.

Usage: cross-bulk-package-receipt.py [--no-row] WORKER ROOT NAME ARCHIVE
"""

import json
import os
from pathlib import Path
import sys

from cross_bulk_digest import archive_digest, file_identity


def write(path, text):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def record(worker, root, name, archive, row=True):
    cache = Path(str(worker) + ".archive")
    saved = json.loads(cache.read_bytes()) if cache.exists() else None
    if saved and file_identity(archive) == saved["identity"]:
        return saved["sha256"]
    digest, current = archive_digest(archive, saved["sha256"] if saved else None)
    write(cache, json.dumps({"identity": current, "sha256": digest}))
    if not saved and row:
        write(Path(str(worker) + ".packaged.result"), f"packaged {root} {name} {digest}\n")
    return digest


if __name__ == "__main__":
    try:
        # --no-row gives the digest and leaves the packaged row to the caller.
        arguments = sys.argv[1:]
        row = arguments[:1] != ["--no-row"]
        worker, root, name, archive = arguments if row else arguments[1:]
        print(record(Path(worker), root, name, Path(archive), row))
    except (OSError, ValueError) as error:
        sys.exit(f"cross-bulk archive receipt: {error}")
