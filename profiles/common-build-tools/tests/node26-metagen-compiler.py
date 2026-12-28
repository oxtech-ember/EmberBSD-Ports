#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Check metagen compiler selection with prepared Node sources and SDK ccache."""
import os
from pathlib import Path
import runpy
import sys
import tempfile

source, cache, compiler = map(Path, sys.argv[1:])
resolve = runpy.run_path(str(source / 'tools/v8_gypfiles/ember_metagen.py'))['compiler_path']
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    alias = root / 'clang++'
    alias.symlink_to(cache.resolve(strict=True))
    os.environ['PATH'] = str(cache.parent)
    os.environ.pop('CCACHE_PATH', None)
    assert resolve(str(alias)) == str(alias)
    os.environ['CCACHE_PATH'] = str(compiler.parent)
    assert os.path.samefile(resolve(str(alias)), compiler)
    assert resolve(str(compiler)) == str(compiler)
    for path in (tmp, str(root / 'missing')):
        os.environ['CCACHE_PATH'] = path
        try:
            resolve(str(alias))
        except RuntimeError:
            continue
        raise AssertionError('metagen accepted an unresolved ccache alias')
