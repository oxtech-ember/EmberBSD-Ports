#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Validate the files declared by an official Rust target-std component."""

from pathlib import Path, PurePosixPath
import os
import stat


def validate_component(component_root: Path, triplet: str) -> set[str]:
    """Return declared target files after checking the complete target subtree."""
    component_root = component_root.resolve(strict=True)
    for path in (component_root / 'lib', component_root / 'lib' / 'rustlib'):
        if path.is_symlink() or not path.is_dir():
            raise ValueError('Rust std archive has a linked or missing library root')
    target_root = component_root / 'lib' / 'rustlib' / triplet
    if not target_root.is_dir() or target_root.is_symlink():
        raise ValueError('Rust std archive has no regular target root')
    if {item.name for item in target_root.iterdir()} != {'lib'}:
        raise ValueError('Rust std target root contains paths outside lib')

    manifest = component_root / 'manifest.in'
    if not manifest.is_file() or manifest.is_symlink():
        raise ValueError('Rust std archive has no regular installer manifest')
    declared: set[str] = set()
    prefix = ('lib', 'rustlib', triplet, 'lib')
    for row in manifest.read_text(encoding='utf-8').splitlines():
        if not row.startswith('file:'):
            raise ValueError('Rust std manifest contains an unsupported record')
        raw = row[5:]
        relative = PurePosixPath(raw)
        if (relative.is_absolute() or '..' in relative.parts or
                relative.as_posix() != raw or relative.parts[:4] != prefix or
                len(relative.parts) <= 4):
            raise ValueError('Rust std manifest contains a non-target library path')
        key = relative.as_posix()
        if key in declared:
            raise ValueError('Rust std manifest contains a duplicate path')
        path = component_root.joinpath(*relative.parts)
        if path.is_symlink() or not path.is_file():
            raise ValueError('Rust std manifest file is missing or linked')
        declared.add(key)
    if not declared:
        raise ValueError('Rust std manifest has no target files')

    actual: set[str] = set()
    actual_dirs: set[str] = set()
    for base, dirs, files in os.walk(target_root, followlinks=False):
        base_path = Path(base)
        for name in dirs:
            path = base_path / name
            if path.is_symlink() or not path.is_dir():
                raise ValueError('Rust std target contains a linked or special directory')
            actual_dirs.add(path.relative_to(target_root).as_posix())
        for name in files:
            path = base_path / name
            mode = path.lstat().st_mode
            if not stat.S_ISREG(mode):
                raise ValueError('Rust std target contains a link or special file')
            actual.add(path.relative_to(component_root).as_posix())
    expected_dirs = set()
    for item in declared:
        relative = PurePosixPath(item).relative_to(PurePosixPath(*prefix[:3]))
        for parent in relative.parents:
            if parent.parts:
                expected_dirs.add(parent.as_posix())
    extra_dirs = actual_dirs - expected_dirs
    allowed_empty = {'lib/self-contained'}
    if any(any((target_root / item).iterdir()) for item in extra_dirs & allowed_empty):
        raise ValueError('Rust std target has an unlisted nonempty directory')
    if actual != declared or extra_dirs - allowed_empty or expected_dirs - actual_dirs:
        raise ValueError('Rust std installer manifest does not match its complete target tree')
    return declared
