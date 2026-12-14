# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Keep archive digests local to a locked package store."""

import hashlib
import os
import stat

from cross_bulk_provider import cached_fingerprint, save_fingerprint


def _identity(info):
    if not stat.S_ISREG(info.st_mode):
        raise ValueError('expected a regular package archive')
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def file_identity(archive):
    return _identity(archive.lstat())


def archive_digest(archive, expected=None):
    """Bind the digest to this file. A memo never supplies the expected digest."""
    before = file_identity(archive)
    memo = archive.parent.parent / 'archive-digests' / archive.name
    use_memo = archive.parent.name == 'All' and not memo.parent.is_symlink()

    def open_archive(name, flags):
        return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)

    with open(archive, 'rb', opener=open_archive) as stream:
        info = os.fstat(stream.fileno())
        if _identity(info) != before:
            raise ValueError(f'archive changed before verification: {archive}')
        signature = [info.st_mode, *before]
        hit = use_memo and expected is not None and cached_fingerprint(memo, signature) == expected
        digest = expected if hit else hashlib.file_digest(stream, 'sha256').hexdigest()
        if _identity(os.fstat(stream.fileno())) != before:
            raise ValueError(f'archive changed during verification: {archive}')
    if file_identity(archive) != before:
        raise ValueError(f'archive changed during verification: {archive}')
    if expected is not None and digest != expected:
        raise ValueError(f'archive differs from its receipt: {archive}')
    if use_memo and not hit:
        try:
            memo.parent.mkdir(mode=0o700, exist_ok=True)
            save_fingerprint(memo, signature, digest)
        except OSError:
            pass  # A read-only store can still supply a verified archive.
    return digest, before
