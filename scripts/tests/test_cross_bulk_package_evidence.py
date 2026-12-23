#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors.
"""Reject a valid archive with old runtime metadata and inspect provider boundaries."""
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

tests = Path(__file__).resolve().parent
scripts = tests.parent
sys.path[:0] = [str(scripts), str(tests)]
import hashlib
import io
import struct
from cross_bulk_provider import (file_record, macho_interface, package_interface,
                                 provider_key, unversioned)

spec = importlib.util.spec_from_file_location('archive', scripts / 'cross-bulk-archive.py')
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)

with tempfile.TemporaryDirectory() as temp:
    from cross_bulk_digest import archive_digest
    store = Path(temp)
    (store / 'All').mkdir()
    path = store / 'All/demo-1.0.tgz'
    path.write_bytes(b'original')
    expected = hashlib.sha256(b'original').hexdigest()
    assert archive_digest(path)[0] == expected
    with patch('hashlib.file_digest', side_effect=AssertionError('read an unchanged archive')):
        assert archive_digest(path, expected)[0] == expected
    memo = store / 'archive-digests' / path.name
    before = path.stat()
    for damage in ('missing', 'truncated', 'wrong checksum'):
        if damage == 'missing':
            memo.unlink()
        elif damage == 'truncated':
            memo.write_text('bad')
        else:
            memo.write_text(expected + ' ' + '0' * 64 + '\n')
        with patch('hashlib.file_digest', wraps=hashlib.file_digest) as digest:
            assert archive_digest(path, expected)[0] == expected
            assert digest.call_count == 1

    def reject_old_digest():
        try:
            archive_digest(path, expected)
        except (ValueError, OSError):
            return
        raise AssertionError('accepted a changed archive')

    path.write_bytes(b'modified')
    os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
    reject_old_digest()
    path.write_bytes(b'original')
    assert archive_digest(path, expected)[0] == expected
    other = store / 'replacement'
    other.write_bytes(b'modified')
    os.utime(other, ns=(before.st_atime_ns, before.st_mtime_ns))
    other.replace(path)
    reject_old_digest()
    path.rename(other)
    path.symlink_to(other)
    reject_old_digest()
    path.unlink()
    path.write_bytes(b'original')
    real_digest = hashlib.file_digest

    def change_during_hash(stream, algorithm):
        digest = real_digest(stream, algorithm)
        other.replace(path)
        return digest

    with patch('hashlib.file_digest', side_effect=change_during_hash):
        reject_old_digest()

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


def interface(name, *, files=None, date='1', extra='', scripts=b'', role='target', links=None, info=None):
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
        # Libtool installs .la metadata with execute bits on Darwin.
        return io.BytesIO(payload[relative.as_posix()]), 0o755 if relative.suffix == '.la' else 0o644
    return package_interface(name, contents.encode(), (info or build).replace('@DATE@', date), open_file,
                             lambda relative: (links or {})[relative.as_posix()], scripts, role=role)


# Ordinary package data needs one payload read, including the MD5 check.
class Once(io.BytesIO):
    def seek(self, *args):
        raise AssertionError('second pass over package data')


for content in (b'1.23 4.56\n' * 8000, b'\0' + b'a' * (2 << 20)):
    checksum = hashlib.md5(content, usedforsecurity=False).hexdigest()
    result = file_record('share/data', Once(content), 0o644, b'2.0', role='target', expected=checksum)
    assert result == ['share/data', ['content', hashlib.sha256(content).hexdigest(), 0]]
assert unversioned(b'libfoo.2.3.dylib libfoo.so.5.1 3.2', b'3.2') == b'libfoo.2.dylib libfoo.so.5 @VERSION@'


before = interface('ft-1.0nb1')
# A rebuild, a new revision or version and new documentation keep the interface.
assert interface('ft-1.0nb2', date='2') == before
assert interface('ft-1.0.1', files={
    'lib/libft.so.6': shared_object('libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 64)], text=b'build-2'),
    'share/doc/ft/README': b'new docs'}) == before
# A native library can also ship a generator. Check both parts independently.
TOOL = {'bin/ftdump': shared_object(None, [], executable=True, text=b'tool-1')}
tool = interface('ft-1.0nb1', files=TOOL, role='native')
assert tool != before
assert interface('ft-1.0nb1', date='2', files={'bin/ftdump': shared_object(
    None, [], executable=True, text=b'tool-2')}, role='native') != tool
assert interface('ft-1.0nb2', files=TOOL, role='native') == tool
assert interface('ft-1.0.1', files=TOOL, role='native') == tool
rebuilt = shared_object('libft.so.6', [('FT_Init', 2, 0), ('ft_table', 1, 64)], text=b'rebuilt')
changed = shared_object('libft.so.6', [('FT_Init', 2, 0)])
assert interface('ft-1.0.1', files={**TOOL, 'lib/libft.so.6': rebuilt}, role='native') == tool
assert interface('ft-1.0.1', files={**TOOL, 'lib/libft.so.6': changed}, role='native') != tool
# Target executables are never run during a cross build.
target_tool = interface('ft-1.0nb1', files=TOOL)
assert target_tool != before
assert interface('ft-1.0.1', files={'bin/ftdump': shared_object(None, [], executable=True, text=b'tool-2')}) \
    == target_tool
assert interface('ft-1.0.1', files={'bin/ftdump': None, 'bin/ftview': TOOL['bin/ftdump']}) != target_tool
# A version update without an ABI change keeps the interface: the version in
# file names, link targets, PROVIDES and text, the minor numbers of a shared
# object file name, comments and version macros of headers, comment lines of
# pkg-config, libtool and CMake files, and libtool current, age and revision.
def release(version, minor, *, header=b'', pc=b'', la=b'', cmake=b'', role='target'):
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
    return interface('ft-' + version, files=files, links=links, info=info, role=role)
old = release('2.15.0', 15)
assert old != before
assert release('2.16.1', 16) == old
assert release('2.16.1', 16, role='native') == old
assert release('2.16.1', 16, role='native', la=b"old_library='libft.a'\n") != old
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
command = struct.pack('<IiiIIIII', 0xfeedfacf, 0x0100000c, 0, 2, 0, 0, 0, 0)
for program in (command, b'#!/bin/sh\necho '):
    original = interface('ft-1.0', files={'libexec/generate': program + b'1.0'}, role='native')
    assert interface('ft-1.1', files={'libexec/generate': program + b'1.0'}, role='native') == original
    assert interface('ft-1.1', files={'libexec/generate': program + b'1.1'}, role='native') != original
try:
    package_interface('ft-1.0.1', b'@name ft-1.0.1\ninclude/ft.h\n@comment MD5:' + b'0' * 32 + b'\n', build,
                      lambda relative: (io.BytesIO(b'x'), 0o644), lambda relative: None, role='target')
except ValueError as error:
    assert 'differs from registered package' in str(error)
else:
    raise AssertionError('trusted a file that differs from its registration')

with tempfile.TemporaryDirectory() as folder:
    prefix = Path(folder) / 'usr/pkg'
    db, cache = prefix / 'pkgdb', Path(folder) / 'cache'
    resolved = Path(folder) / 'resolved'
    (prefix / 'bin').mkdir(parents=True)
    (prefix / 'share').mkdir()
    command = prefix / 'bin/generate'
    module = prefix / 'share/generate.cmake'
    alias = prefix / 'bin/g'

    def generator(version, kind='tool', *, program=TOOL['bin/ftdump'], config=b'set(X 1.0)',
                  link='generate', mode=0o755, recipe='devel/generate'):
        name = 'generate-' + version
        resolved.write_text(f'{kind} generate>=1 {name}\n')
        pkg = db / name
        pkg.mkdir(parents=True, exist_ok=True)
        command.write_bytes(program)
        command.chmod(mode)
        module.write_bytes(config)
        alias.unlink(missing_ok=True)
        alias.symlink_to(link)
        (pkg / '+CONTENTS').write_text(
            f'@cwd /usr/pkg\n@name {name}\nbin/generate\n@comment MD5:{hashlib.md5(program).hexdigest()}\n'
            f'share/generate.cmake\n@comment MD5:{hashlib.md5(config).hexdigest()}\nbin/g\n@comment Symlink:{link}\n')
        (pkg / '+BUILD_INFO').write_text(f'PKGPATH={recipe}\n')
        return provider_key(resolved.read_text(), prefix / 'no-target-db', db, cache=cache)

    # No recipe enrollment. Hash modules and links as well as the command.
    initial = generator('1.0')
    # A new process has no in-memory evidence. Verify a disk hit without
    # opening files for hashing, then make sure a broken entry cannot win.
    slot, = cache.iterdir()
    def cached_tool():
        return provider_key(resolved.read_text(), prefix / 'no-target-db', db, cache=cache)
    with patch('cross_bulk_provider.package_records', side_effect=AssertionError('read a warm payload')):
        assert cached_tool() == initial
    # A parallel installation can change a file stamp during a cold read.
    # Discard the incomplete observation and require one stable pair.
    slot.unlink()
    with patch('cross_bulk_provider.installed_stamps', side_effect=[[1], [2], [2], [2]]) as stamps:
        assert cached_tool() == initial and stamps.call_count == 4
    slot.unlink()
    with patch('cross_bulk_provider.installed_stamps', side_effect=[[1], [2], [3], [4]]):
        try:
            cached_tool()
        except ValueError as error:
            assert 'provider changed' in str(error)
        else:
            raise AssertionError('accepted an unstable provider')
    assert not slot.exists()
    slot.write_bytes(b'truncated')
    assert cached_tool() == initial
    assert slot.read_bytes() != b'truncated'
    slot.unlink()
    os.mkfifo(slot)
    assert cached_tool() == initial and slot.is_file()
    slot.unlink()
    slot.symlink_to(command)
    assert cached_tool() == initial and not slot.is_symlink()
    assert command.read_bytes() == TOOL['bin/ftdump']
    # Changes to a registered file invalidate the memo even if size and
    # modification time match. A failed verification cannot update it.
    saved = slot.read_bytes()
    stat = command.stat()
    command.write_bytes(b'x' * stat.st_size)
    os.utime(command, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    try:
        cached_tool()
    except ValueError as error:
        assert 'differs from registered package' in str(error)
    else:
        raise AssertionError('trusted changed tool bytes')
    assert slot.read_bytes() == saved
    assert initial == generator('1.0nb1') == generator('1.1')
    assert list(cache.iterdir()) == [slot]  # Revisions do not grow the store.
    assert initial != generator('1.0', program=b'#!/bin/sh\nexit 1\n')
    assert initial != generator('1.1', config=b'set(X 1.1)')
    assert initial != generator('1.0', link='./generate')
    assert initial != generator('1.0', mode=0o644)
    assert initial != generator('1.0', recipe='other/generate')
    assert initial != generator('1.0', 'bootstrap') == generator('1.1', 'bootstrap')
    alias.unlink()
    alias.symlink_to('different')
    try:
        cached_tool()
    except ValueError as error:
        assert 'symlink differs' in str(error)
    else:
        raise AssertionError('trusted changed tool link')

# A case-insensitive host can store a manual page and its alias as one file.
with tempfile.TemporaryDirectory() as folder:
    from cross_bulk_provider import installed_interface
    prefix = Path(folder) / 'usr/pkg'
    db = prefix / 'pkgdb'
    pkg = db / 'ft-1.0'
    pkg.mkdir(parents=True)
    (pkg / '+BUILD_INFO').write_text(build)
    manual = prefix / 'man/man3/Trace.3'
    manual.parent.mkdir(parents=True)
    alias = manual.with_name('TRACE.3')
    manual.write_bytes(b'manual')
    if not alias.exists():
        # Model the same inode on case-sensitive CI hosts.
        os.link(manual, alias)
    md5 = hashlib.md5(manual.read_bytes(), usedforsecurity=False).hexdigest()
    contents = ('@cwd /usr/pkg\n@name ft-1.0\nman/man3/TRACE.3\n@comment Symlink:Trace.3\n'
                f'man/man3/Trace.3\n@comment MD5:{md5}\n')
    (pkg / '+CONTENTS').write_text(contents)
    expected = package_interface('ft-1.0', contents.encode(), build,
                                 lambda path: (io.BytesIO(b'manual'), 0o644),
                                 lambda path: 'Trace.3', role='target')
    def manual_key(names):
        with patch('cross_bulk_provider.os.listdir', return_value=names):
            return installed_interface(db, 'ft-1.0', role='target')
    assert manual_key(['Trace.3']) == expected
    for names in (['TRACE.3', 'Trace.3'], ['Other.3']):
        try:
            manual_key(names)
        except (ValueError, OSError):
            pass
        else:
            raise AssertionError('accepted a replaced manual page link')
    manual.write_bytes(b'changed')
    try:
        manual_key(['Trace.3'])
    except ValueError as error:
        assert 'differs from registered package' in str(error)
    else:
        raise AssertionError('accepted a changed manual page')


with tempfile.TemporaryDirectory() as folder:
    prefix = Path(folder) / 'usr/pkg'
    db, cache = prefix / 'pkgdb', Path(folder) / 'cache'
    resolved = Path(folder) / 'resolved'
    dso = prefix / 'lib/libft.so.6'
    dso.parent.mkdir(parents=True)
    def install(name, library):
        dso.write_bytes(library)
        md5 = hashlib.md5(library).hexdigest()
        pkg = db / name
        pkg.mkdir(parents=True)
        (pkg / '+CONTENTS').write_text(f'@cwd /usr/pkg\n@name {name}\nlib/libft.so.6\n@comment MD5:{md5}\n')
        (pkg / '+BUILD_INFO').write_text(build)
        return name
    def current(native=False, kind='full'):
        resolved.write_text(f'{kind} ft>=1 {installed_name}\n')
        return provider_key(resolved.read_text(), db, db, native=native, cache=cache)
    installed_name = install('ft-1.0', LIBRARY)
    dso.chmod(0o755)  # A shared object can have execute bits.
    initial = current()
    assert current(native=True) == initial
    tool_key = current(kind='tool')
    installed_name = install('ft-1.0.1', rebuilt)
    # The same package can serve both roles in a native build. The tool
    # needs its exact runtime files. A library consumer needs only the ABI.
    assert current(kind='tool') != tool_key
    assert current() == current(native=True) == initial
    installed_name = install('ft-1.1', changed)
    assert current() == current(native=True) != initial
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
print('PASS: archive requirements, packaged leaves, host tool content and library interfaces')
