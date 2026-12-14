#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors.
"""Reject a valid archive with old runtime metadata and inspect provider boundaries."""
import importlib.util
from pathlib import Path
import sys
import tempfile

tests = Path(__file__).resolve().parent
scripts = tests.parent
sys.path[:0] = [str(scripts), str(tests)]
import hashlib
import io
import struct
from cross_bulk_provider import BUILD_DRIVERS, macho_interface, package_interface, provider_key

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
    assert archive.validate(binary, name, required, [str(info)], operation='package') == 'package'
    assert archive.validate(binary, name, required, [str(info)], operation='reuse') == 'replace'
    installed.write_text(binary.read_text())
    assert archive.validate(binary, name, required, [str(info)], operation='reuse') == 'current'
    # A leaf is only packaged: no registration is the archive's own state.
    installed.unlink()
    assert archive.validate(binary, name, required, [str(info)], operation='reuse') == 'install'
    installed.write_text(manifest)
    refuse()

from elf_fixture import shared_object

build = 'OPSYS=NetBSD\nMACHINE_ARCH=aarch64\nLOCALBASE=/usr/pkg\nPKGPATH=graphics/freetype2\nPROVIDES=/usr/pkg/lib/libft.so.6\nBUILD_DATE=@DATE@\n'
LIBRARY = shared_object('libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 64)], text=b'build-1')


def interface(name, *, files=None, date='1', extra='', scripts=b'', runs=False, links=None, info=None):
    payload = {'include/ft.h': b'header', 'lib/libft.a': b'static', 'lib/libft.so.6': LIBRARY,
               'share/doc/ft/README': b'docs'}
    payload.update(files or {})
    payload = {path: data for path, data in payload.items() if data is not None}
    contents = f'@cwd /usr/pkg\n@name {name}\n@blddep bzip2-1\n@pkgdep bzip2>=1\n'
    for path, data in payload.items():
        contents += f'{path}\n@comment MD5:{hashlib.md5(data).hexdigest()}\n'
    for path, target in (links or {}).items():
        contents += f'{path}\n@comment Symlink:{target}\n'
    contents += '@cwd /usr/pkg\n@ignore\n+BUILD_INFO\n' + extra
    def open_file(relative):
        return io.BytesIO(payload[relative.as_posix()]), 0o644
    return package_interface(name, contents.encode(), (info or build).replace('@DATE@', date), open_file,
                             lambda relative: (links or {})[relative.as_posix()], scripts, runs=runs)


# Only a verified unchanged tool payload can share a key across versions.
assert BUILD_DRIVERS['checkperms'] == 'sysutils/checkperms'
for driver, recipe in BUILD_DRIVERS.items():
    native_info = build.replace('graphics/freetype2', recipe)
    def driver_key(version, payload, info=native_info):
        return interface(driver + '-' + version, runs=True, info=info,
                         files={'bin/tool': shared_object(None, [], executable=True, text=payload)})
    assert driver_key('1.0', b'unchanged') == driver_key('1.1nb1', b'unchanged')
    assert driver_key('1.12', b'unchanged') == driver_key('1.12nb1', b'unchanged')
    assert driver_key('1.0', b'old') != driver_key('1.0', b'new')
    assert driver_key('1.0', b'same', build) != driver_key('1.1', b'same', build)

before = interface('ft-1.0nb1')
# A rebuild, a new revision or version and new documentation keep the interface.
assert interface('ft-1.0nb2', date='2') == before
assert interface('ft-1.0.1', files={
    'lib/libft.so.6': shared_object('libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 64)], text=b'build-2'),
    'share/doc/ft/README': b'new docs'}) == before
# A provider with an executable that runs on the build host (a tool such as
# moc) is keyed by its full name: a rebuild keeps it, a new version or
# revision changes it. A target provider's executable does not run in a cross
# build: it is keyed by its path only.
TOOL = {'bin/ftdump': shared_object(None, [], executable=True, text=b'tool-1')}
tool = interface('ft-1.0nb1', files=TOOL, runs=True)
assert tool != before
assert interface('ft-1.0nb1', date='2', files={'bin/ftdump': shared_object(
    None, [], executable=True, text=b'tool-2')}, runs=True) == tool
assert interface('ft-1.0nb2', files=TOOL, runs=True) != tool
assert interface('ft-1.0.1', files=TOOL, runs=True) != tool
target_tool = interface('ft-1.0nb1', files=TOOL)
assert target_tool != before
assert interface('ft-1.0.1', files={'bin/ftdump': shared_object(None, [], executable=True, text=b'tool-2')}) \
    == target_tool
assert interface('ft-1.0.1', files={'bin/ftdump': None, 'bin/ftview': TOOL['bin/ftdump']}) != target_tool
# A version update without an ABI change keeps the interface: the version in
# file names, link targets, PROVIDES and text, the minor numbers of a shared
# object file name, comments and version macros of headers, comment lines of
# pkg-config, libtool and CMake files, and libtool current, age and revision.
def release(version, minor, *, header=b'', pc=b'', la=b'', cmake=b''):
    so = f'lib/libft.so.6.{minor}.0'
    files = {'lib/libft.so.6': None, so: LIBRARY,
             'include/ft.h': (b'/* FreeType ' + version.encode() + b', built today */\n'
                              b'#define FT_VERSION_STRING "' + version.encode() + b'"\n'
                              b'#define FREETYPE_MINOR_VERSION ' + str(minor).encode() + b'\n'
                              b'#define PNG_LIBPNG_VER 10' + str(minor).encode() + b'\n'
                              b'#  define   FT_CHECK_VERSION(a)  ((a) <= FREETYPE_MINOR_VERSION)\n'
                              b'struct ft { int a; };  // ' + version.encode() + b'\n' + header),
             'lib/pkgconfig/ft.pc': (b'# generated for ' + version.encode() + b'\nprefix=/usr/pkg\n'
                                     b'Name: ft\nVersion: ' + version.encode() + b'\nLibs: -L${prefix}/lib -lft\n' + pc),
             'lib/libft.la': (b"# libft.la - a libtool library file\ndlname='libft.so.6'\n"
                              b"library_names='libft.so.6." + str(minor).encode() + b".0 libft.so.6 libft.so'\n"
                              b'current=' + str(6 + minor).encode() + b'\nage=' + str(minor).encode() +
                              b'\nrevision=' + str(minor).encode() + b"\ndependency_libs=' -lz'\n" + la),
             'lib/cmake/ft/ftConfigVersion.cmake': (b'# Generated by CMake\nset(PACKAGE_VERSION "' + version.encode() +
                                                    b'")\nset(FT_LOCATION "${PREFIX}/' + so.encode() + b'")\n' + cmake),
             f'share/ft-{version}/data': b'data',
             'lib/ft/include/ftconfig.h': b'/* ' + version.encode() + b' */\n#define FT_CONFIG 1\n'}
    links = {'lib/libft.so': f'libft.so.6.{minor}.0', 'lib/libft.so.6': f'libft.so.6.{minor}.0'}
    info = build.replace('libft.so.6\n', f'libft.so.6.{minor}.0\n')
    return interface('ft-' + version, files=files, links=links, info=info)
old = release('2.15.0', 15)
assert old != before
assert release('2.16.1', 16) == old
# A real change of a header, pkg-config, libtool or CMake statement is an
# interface change, and so is a version macro that names an ABI.
assert release('2.16.1', 16, header=b'struct ft2 { long b; };\n') != old
assert release('2.16.1', 16, header=b'#define FT_ABI_VERSION 2\n') != release('2.16.1', 16, header=b'#define FT_ABI_VERSION 1\n')
assert release('2.16.1', 16, pc=b'Requires: zlib\n') != old
assert release('2.16.1', 16, la=b"old_library='libft.a'\n") != old
assert release('2.16.1', 16, cmake=b'set(FT_DEFINITIONS -DFT2)\n') != old
# A version without a dot and shorter than four characters stays in the text.
assert interface('ft-61', files={'include/ft.h': b'#if 61\n'}) != interface('ft-62', files={'include/ft.h': b'#if 62\n'})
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
                      lambda relative: (io.BytesIO(b'x'), 0o644), lambda relative: None, runs=False)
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
print('PASS: exact Qt archive and installed requirements, a packaged-only leaf; provider ABI of ELF, Mach-O, headers, pkg-config, libtool, CMake and static archives without the version')
