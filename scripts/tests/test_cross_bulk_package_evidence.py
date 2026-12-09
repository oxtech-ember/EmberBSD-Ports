#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors.
"""Reject a valid archive with old runtime metadata and inspect provider boundaries."""
import importlib.util
from pathlib import Path
import sys
import tempfile

scripts = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(scripts))
import hashlib
import io
import struct
from cross_bulk_provider import macho_interface, package_interface, provider_key

spec = importlib.util.spec_from_file_location('archive', scripts / 'cross-bulk-archive.py')
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    info = root / 'pkg_info'
    info.write_text('#!/bin/sh\ncat "$3"\n')
    info.chmod(0o700)
    # The selected pkg_info emits the archive or installed registration.
    name = 'qt6-qtbase-devel-6.12.0nb24'
    binary = root / 'binary'
    installed = root / 'db'
    required = root / 'resolved'
    manifest = '@name ' + name + '\n@pkgdep qt6-qtbase-6.12.0nb20\n'
    binary.write_text(manifest)
    installed.write_text(manifest)
    info.write_text('#!/bin/sh\n[ "$1" != -e ] || exec test -f "' + str(installed) + '"\n'
                    'case "$3" in /*) cat "$3" ;; *) cat "' + str(installed) + '" ;; esac\n')
    required.write_text('full\tqt6-qtbase-6.12.0nb21\tqt6-qtbase-6.12.0nb21\n')
    def refuse():
        try:
            archive.validate(binary, name, required, [str(info)])
        except ValueError:
            return
        raise AssertionError('accepted mismatched metadata')
    refuse()
    binary.write_text(manifest.replace('nb20', 'nb21'))
    refuse()
    installed.write_text(binary.read_text())
    archive.validate(binary, name, required, [str(info)])
    # A leaf is only packaged: no registration is the archive's own state.
    installed.unlink()
    archive.validate(binary, name, required, [str(info)])
    installed.write_text(manifest)
    refuse()

from elf_fixture import shared_object

build = 'OPSYS=NetBSD\nMACHINE_ARCH=aarch64\nLOCALBASE=/usr/pkg\nPKGPATH=graphics/freetype2\nPROVIDES=/usr/pkg/lib/libft.so.6\nBUILD_DATE=@DATE@\n'
LIBRARY = shared_object('libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 64)], text=b'build-1')


def interface(name, *, files=None, date='1', extra='', scripts=b''):
    payload = {'include/ft.h': b'header', 'lib/libft.a': b'static', 'lib/libft.so.6': LIBRARY,
               'share/doc/ft/README': b'docs'}
    payload.update(files or {})
    contents = f'@cwd /usr/pkg\n@name {name}\n@blddep bzip2-1\n@pkgdep bzip2>=1\n'
    for path, data in payload.items():
        contents += f'{path}\n@comment MD5:{hashlib.md5(data).hexdigest()}\n'
    contents += '@cwd /usr/pkg\n@ignore\n+BUILD_INFO\n' + extra
    def open_file(relative):
        return io.BytesIO(payload[relative.as_posix()]), 0o644
    return package_interface(name, contents.encode(), build.replace('@DATE@', date), open_file,
                             lambda relative: None, scripts)


before = interface('ft-1.0nb1')
# A rebuild, a new revision or version and new documentation keep the interface.
assert interface('ft-1.0nb2', date='2') == before
assert interface('ft-1.0.1', files={
    'lib/libft.so.6': shared_object('libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 64)], text=b'build-2'),
    'share/doc/ft/README': b'new docs'}) == before
# A package with an executable (a build tool such as moc) is keyed by its
# full name: a rebuild keeps it, a new version or revision changes it.
TOOL = {'bin/ftdump': shared_object(None, [], executable=True, text=b'tool-1')}
tool = interface('ft-1.0nb1', files=TOOL)
assert tool != before
assert interface('ft-1.0nb1', date='2', files={'bin/ftdump': shared_object(
    None, [], executable=True, text=b'tool-2')}) == tool
assert interface('ft-1.0nb2', files=TOOL) != tool
assert interface('ft-1.0.1', files=TOOL) != tool
# The SONAME, exported symbols, exported data sizes, headers and static
# libraries are the interface.
assert interface('different-ft-1.0.1') != before
assert interface('ft-1.0.1', files={'include/ft.h': b'new header'}) != before
assert interface('ft-1.0.1', files={'lib/libft.a': b'new static'}) != before
assert interface('ft-1.0.1', files={'lib/libft.so.6': shared_object(
    'libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 64), ('FT_New', 2, 0)])}) != before
assert interface('ft-1.0.1', files={'lib/libft.so.6': shared_object(
    'libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 128)])}) != before
assert interface('ft-1.0.1', files={'lib/libft.so.6': shared_object(
    'libft.so.7', [('FT_Init', 2, 0), ('ft_table', 1, 64)])}) != before
assert interface('ft-1.0.1', scripts=b'#!/bin/sh\n') != before


def dylib(symbols, compatibility=0x10000):
    """A thin 64-bit Mach-O dylib: LC_ID_DYLIB and LC_SYMTAB of (name, n_type) pairs."""
    name = b'@rpath/libft.6.dylib\0'.ljust(24, b'\0')
    ident = struct.pack('<IIIIII', 0xd, 24 + len(name), 24, 0, 0x10000, compatibility) + name
    strings = b'\0' + b''.join(symbol.encode() + b'\0' for symbol, _ in symbols)
    symoff = 32 + len(ident) + 24
    stroff = symoff + 16 * len(symbols)
    table, position = b'', 1
    for symbol, kind in symbols:
        table += struct.pack('<IBBHQ', position, kind, 1, 0, 0)
        position += len(symbol) + 1
    symtab = struct.pack('<IIIIII', 0x2, 24, symoff, len(symbols), stroff, len(strings))
    header = struct.pack('<IiiIIIII', 0xfeedfacf, 0x0100000c, 0, 6, 2, len(ident) + 24, 0, 0)
    return io.BytesIO(header + ident + symtab + table + strings)


# A Mach-O dylib: install name, compatibility version and exported symbols;
# local, private external and undefined symbols are not part of it.
exported = [('_FT_Init', 0x0f), ('_local', 0x0e), ('_hidden', 0x1f), ('_malloc', 0x01)]
macho = macho_interface(dylib(exported))
assert macho == ['macho-dylib', '@rpath/libft.6.dylib', 0x10000, ['_FT_Init']], macho
assert macho_interface(dylib(exported + [('_FT_New', 0x0f)])) != macho
assert macho_interface(dylib([('_local', 0x0e)])) != macho
assert macho_interface(dylib(exported, 0x20000)) != macho
assert macho_interface(dylib(exported[:1] + [('_other_local', 0x0e)])) == macho
try:
    package_interface('ft-1.0.1', b'@name ft-1.0.1\ninclude/ft.h\n@comment MD5:' + b'0' * 32 + b'\n', build,
                      lambda relative: (io.BytesIO(b'x'), 0o644), lambda relative: None)
except ValueError as error:
    assert 'differs from registered package' in str(error)
else:
    raise AssertionError('trusted a file that differs from its registration')

with tempfile.TemporaryDirectory() as folder:
    prefix = Path(folder) / 'usr/pkg'
    db, cache = prefix / 'pkgdb', Path(folder) / 'cache'
    resolved = Path(folder) / 'resolved'
    dso = prefix / 'lib/libft.so.6'
    dso.parent.mkdir(parents=True)
    def install(name, library):
        dso.write_bytes(library)
        md5 = hashlib.md5(library).hexdigest()
        resolved.write_text('full ft>=1 ' + name + '\n')
        pkg = db / name
        pkg.mkdir(parents=True)
        (pkg / '+CONTENTS').write_text(f'@cwd /usr/pkg\n@name {name}\nlib/libft.so.6\n@comment MD5:{md5}\n')
        (pkg / '+BUILD_INFO').write_text(build)
    def current():
        return provider_key(resolved, db, db, cache=cache)
    install('ft-1.0', LIBRARY)
    initial = current()
    install('ft-1.0.1', shared_object('libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 64)], text=b'rebuilt'))
    assert current() == initial
    install('ft-1.1', shared_object('libft.so.6', [('FT_Init', 2, 0)]))
    assert current() != initial
    dso.write_bytes(LIBRARY)
    before_cache = set(cache.iterdir())
    for _ in range(2):
        try:
            current()
        except ValueError as error:
            assert 'differs from registered package' in str(error)
        else:
            raise AssertionError('trusted changed installed file')
        assert set(cache.iterdir()) == before_cache
print('PASS: exact Qt archive and installed requirements, a packaged-only leaf; provider interface of ELF, Mach-O, headers and static archives')
