#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""A saved resolver answer is valid only for the same selection and databases."""
import os
from pathlib import Path
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cross_bulk_provider import restore_resolution, save_resolution


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    target, native = root / 'target', root / 'native'
    answer = root / 'one.rdepends'
    cache = root / 'memo'
    for db, name in ((target, 'lib-1.0'), (native, 'generator-1.0')):
        package = db / name
        package.mkdir(parents=True)
        (package / '+BUILD_INFO').write_text('OBJECT_FMT=ELF\n')
        (package / '+CONTENTS').write_text('@name ' + name + '\n')
    rows = 'full lib>=1 lib-1.0\ntool generator>=1 generator-1.0\n'
    context = 'one'

    def save(data=rows):
        answer.write_text(data)
        save_resolution(cache, answer, context, target, native, time.time_ns() + 1)
        answer.unlink()

    def hit(identity=context):
        if not restore_resolution(cache, answer, identity, target, native):
            assert not answer.exists()
            return False
        assert answer.read_text() == rows
        answer.unlink()
        return True

    assert not hit()
    save()
    assert hit() and not hit('changed-recipe') and hit()
    (target / 'lib-1.1').mkdir()
    assert not hit()
    save()
    (native / 'generator-1.1').mkdir()
    assert not hit()
    save()
    info = native / 'generator-1.0/+BUILD_INFO'
    old = info.stat()
    info.write_text('OBJECT_FMT=aout\n')
    os.utime(info, ns=(old.st_atime_ns, old.st_mtime_ns))
    assert not hit()
    save()
    cache.write_bytes(cache.read_bytes().replace(b'lib-1.0', b'lib-1.1'))
    assert not hit()
    save()
    cache.unlink()
    answer.write_text(rows)
    save_resolution(cache, answer, context, target, native, 0)
    assert not cache.exists(), 'a database changed during the query'
    answer.unlink()
    save('')
    assert restore_resolution(cache, answer, context, target, native)
    assert answer.read_bytes() == b''
    answer.unlink()
    (target / 'later-1').mkdir()
    assert not hit()
print('PASS: resolver selection, both databases, registration edits, races and damage')
