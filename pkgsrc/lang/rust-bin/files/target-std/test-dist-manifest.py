#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Check official Rust std manifests and reject incomplete target layouts."""

import argparse
import io
from pathlib import Path, PurePosixPath
import shutil
import tarfile
import tempfile

from dist_manifest import validate_component

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--aarch64-archive', type=Path, required=True)
p.add_argument('--wasi-archive', type=Path, required=True)
a = p.parse_args()


def extract(archive: Path, triplet: str, root: Path) -> Path:
    component = 'rust-std-1.100.1-' + triplet
    root.mkdir(parents=True, exist_ok=True)
    destination = root / component
    if destination.is_symlink():
        raise ValueError('linked component extraction destination')
    if destination.exists():
        if not destination.is_dir():
            raise ValueError('non-directory component extraction destination')
        shutil.rmtree(destination)
    with tarfile.open(archive, 'r:xz') as package:
        names = set()
        members = package.getmembers()
        for member in members:
            name = PurePosixPath(member.name)
            if (name.is_absolute() or '..' in name.parts or not name.parts or
                    name.as_posix() != member.name or name.parts[0] != component or
                    member.name in names):
                raise ValueError('unsafe or duplicate archive member')
            names.add(member.name)
            if not (member.isdir() or member.isfile()):
                raise ValueError('archive has a link or special member')
        package.extractall(root, members=members, filter='data')
    result = root / component / ('rust-std-' + triplet)
    validate_component(result, triplet)
    return result


with tempfile.TemporaryDirectory(prefix='rust-std-manifest-') as temp:
    root = Path(temp)
    extract(a.aarch64_archive.resolve(strict=True), 'aarch64-unknown-netbsd', root/'aarch64')
    print('PASS: official AArch64 1.100.1 component matches its manifest')
    wasi = extract(a.wasi_archive.resolve(strict=True), 'wasm32-wasip1', root/'wasi')
    nested = wasi/'lib/rustlib/wasm32-wasip1/lib/self-contained/libc.a'
    if not nested.is_file():
        raise SystemExit('official WASI component lacks nested self-contained libc.a')
    print('PASS: official WASI 1.100.1 nested self-contained files match its manifest')

    duplicate = root/'duplicate'
    shutil.copytree(wasi, duplicate)
    manifest = duplicate/'manifest.in'
    rows = manifest.read_text(encoding='utf-8').splitlines()
    manifest.write_text('\n'.join(rows + [rows[-1]]) + '\n', encoding='utf-8')
    try:
        validate_component(duplicate, 'wasm32-wasip1')
    except ValueError as exc:
        if 'duplicate' not in str(exc):
            raise
    else:
        raise SystemExit('duplicate manifest path was accepted')
    print('PASS: duplicate manifest entries are rejected')

    extra = root/'extra'
    shutil.copytree(wasi, extra)
    (extra/'lib/rustlib/wasm32-wasip1/lib/unlisted.rlib').write_bytes(b'fixture')
    try:
        validate_component(extra, 'wasm32-wasip1')
    except ValueError as exc:
        if 'manifest' not in str(exc):
            raise
    else:
        raise SystemExit('unlisted target file was accepted')
    print('PASS: unlisted nested target files are rejected')

    outside = root/'outside-lib'
    shutil.copytree(wasi, outside)
    (outside/'lib/rustlib/wasm32-wasip1/share').mkdir()
    try:
        validate_component(outside, 'wasm32-wasip1')
    except ValueError as exc:
        if 'outside lib' not in str(exc):
            raise
    else:
        raise SystemExit('target path outside lib was accepted')
    print('PASS: target paths outside lib are rejected')

    empty = root/'empty-dir'
    shutil.copytree(wasi, empty)
    (empty/'lib/rustlib/wasm32-wasip1/lib/unlisted-empty').mkdir()
    try:
        validate_component(empty, 'wasm32-wasip1')
    except ValueError as exc:
        if 'manifest' not in str(exc):
            raise
    else:
        raise SystemExit('unneeded empty directory was accepted')
    print('PASS: unneeded target directories are rejected')

    # Reuse one destination with a complete archive followed by a manifest
    # whose target file is absent. The old file must not mask the omission.
    repeat_root = root/'repeat'
    triplet = 'wasm32-wasip1'
    component = 'rust-std-1.100.1-' + triplet
    prefix = component + '/rust-std-' + triplet + '/'
    manifest_text = 'file:lib/rustlib/' + triplet + '/lib/one.rlib\n'
    def write_fixture(path: Path, include_file: bool) -> None:
        with tarfile.open(path, 'w:xz') as package:
            entries = [(prefix + 'manifest.in', manifest_text.encode())]
            if include_file:
                entries.append((prefix + 'lib/rustlib/' + triplet + '/lib/one.rlib', b'x'))
            for name, body in entries:
                info = tarfile.TarInfo(name)
                info.size = len(body)
                info.mode = 0o644
                package.addfile(info, io.BytesIO(body))
    complete = root/'complete.tar.xz'
    partial = root/'partial.tar.xz'
    write_fixture(complete, True)
    write_fixture(partial, False)
    extract(complete, triplet, repeat_root)
    try:
        extract(partial, triplet, repeat_root)
    except ValueError as exc:
        if 'missing' not in str(exc) and 'manifest' not in str(exc):
            raise
    else:
        raise SystemExit('incomplete second archive reused a stale target file')
    print('PASS: incomplete second extraction cannot reuse a stale component file')
