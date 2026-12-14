#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""A saved resolver answer is valid only for the same selection and databases."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cross_bulk_provider import provider_key, restore_resolution, save_resolution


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
        save_resolution(cache, data, context, target, native, time.time_ns() + 1)

    def hit(identity=context):
        text = restore_resolution(cache, identity, target, native)
        if text is None:
            return False
        assert text == rows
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
    save_resolution(cache, rows, context, target, native, 0)
    assert not cache.exists(), 'a database changed during the query'
    save('')
    assert restore_resolution(cache, context, target, native) == ''
    answer.write_text('')
    helper = Path(__file__).resolve().parents[1] / 'cross_bulk_provider.py'
    command = [sys.executable, '-B', str(helper), str(answer), str(target), str(native),
               '--context', context, '--cache', str(root / 'interfaces')]
    expected = provider_key('', target, native) + '\n'
    started = root / 'started'
    started.touch()
    os.utime(started, (time.time() + 1,) * 2)
    cache.unlink()
    write = [*command, '--save-resolution', str(cache), '--started', str(started)]
    unavailable = [*command, '--save-resolution', str(root / 'absent' / 'memo'), '--started', str(started)]
    optional = subprocess.run(unavailable, capture_output=True, text=True, check=True)
    assert optional.stdout == expected and 'Cannot save resolver answer' in optional.stderr
    assert subprocess.check_output(write, text=True) == expected
    assert cache.is_file()
    answer.unlink()
    restore = [*command, '--restore-resolution', str(cache)]
    assert subprocess.check_output(restore, text=True) == expected
    assert answer.read_bytes() == b''
    # The catalog, resumed stages and standalone packages use the same keys
    # as the original newline-delimited shell input to shasum.
    recipe = 'a' * 64
    producer = root / 'producer'
    verified = root / 'verified'
    record = b'pair-1.0 archive recipe providers\n'
    producer.write_bytes(record)
    verified.write_bytes(record)
    paired = ['--producer', str(verified), str(producer)]
    stage = 'stage-' + hashlib.sha256(expected.encode() + record).hexdigest()
    for args, providers in [([], expected.strip()), (['--standalone'], 'standalone-' + expected.strip()),
                            (paired, stage)]:
        key = hashlib.sha256(f'cross-bulk-reuse-key-v1\n{recipe}\n{providers}\n'.encode()).hexdigest()
        assert subprocess.check_output([*command, *args], text=True) == providers + '\n'
        assert subprocess.check_output([*restore, *args, '--recipe', recipe], text=True) == f'{providers} {key}\n'
    producer.write_bytes(b'changed\n')
    mismatch = subprocess.run([*command, *paired, '--recipe', recipe], capture_output=True)
    assert mismatch.returncode and not mismatch.stdout
    answer.unlink()
    (target / 'later-1').mkdir()
    miss = subprocess.run(restore, capture_output=True)
    assert miss.returncode == 1 and not miss.stdout and not answer.exists()
    assert not hit()
print('PASS: resolver selection, both databases, registration edits, races and damage')
