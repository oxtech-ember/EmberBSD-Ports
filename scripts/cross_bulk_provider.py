#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Fingerprint the interface of the installed providers of one package.

A consumer is built again only when the interface of a provider changed, not
when the provider was merely rebuilt or got a new version. The interface of
an installed package is:

* each ELF shared object: its SONAME and its exported dynamic symbols with
  their versions, types and bindings, and the sizes of exported data;
* each Mach-O dylib: its install name, compatibility version and exported
  symbols;
* each ELF or Mach-O executable: its path, and the full package name
  (version and revision) of its package: a build tool such as moc can change
  its output without an interface change;
* every other file (headers, pkg-config and CMake exports, libtool archives,
  static libraries, objects, data): its full content and execute bits;
* documentation (share/doc, man, info, gtk-doc, locale): nothing;
* symbolic links: their targets;
* the package base name, the ABI fields of +BUILD_INFO (ABI, OPSYS,
  OS_VERSION, MACHINE_ARCH, OBJECT_FMT, LOCALBASE, PKGPATH, PROVIDES) and
  the install scripts.

For a package without executables, the version, PKGREVISION, dependency
patterns, build dates and the bytes of shared objects are not part of it. Every registered file is checked against
its recorded MD5 checksum first; a difference is an error.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import struct
import sys
import tempfile

SCHEMA = 'provider-interface-v2'
ABI_FIELDS = ('ABI=', 'LOCALBASE=', 'OPSYS=', 'OS_VERSION=', 'MACHINE_ARCH=', 'OBJECT_FMT=', 'PKGPATH=',
              'PROVIDES=')
DOCUMENTATION = ('share/doc/', 'share/man/', 'man/', 'share/info/', 'info/', 'share/gtk-doc/',
                 'share/locale/')
METADATA = ('+COMMENT', '+DESC', '+BUILD_VERSION', '+BUILD_INFO', '+SIZE_PKG', '+SIZE_ALL',
            '+DISPLAY', '+MTREE_DIRS', '+INSTALL', '+DEINSTALL', '+REQUIRED_BY', '+PRESERVE', '+INSTALLED_INFO')


def digest(value):
    return hashlib.sha256(value).hexdigest()


def encoded(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True).encode()


class _Reader:
    def __init__(self, stream):
        self.stream = stream

    def read(self, offset, length):
        self.stream.seek(offset)
        data = self.stream.read(length)
        if len(data) != length:
            raise ValueError('truncated binary')
        return data


def _cstring(table, offset):
    end = table.find(b'\0', offset)
    if offset >= len(table) or end < 0:
        raise ValueError('invalid ELF string offset')
    return table[offset:end].decode('utf-8', 'surrogateescape')


def elf_interface(stream):
    """Return the interface of an ELF file, or None for a relocatable object."""
    read = _Reader(stream).read
    ident = read(0, 16)
    wide, order = {1: False, 2: True}[ident[4]], {1: '<', 2: '>'}[ident[5]]
    header = read(16, 48 if wide else 36)
    fields = struct.unpack(order + ('HHIQQQIHHHHHH' if wide else 'HHIIIIIHHHHHH'), header)
    kind, phoff, shoff, phentsize, phnum, shentsize, shnum = (
        fields[0], fields[4], fields[5], fields[8], fields[9], fields[10], fields[11])
    if kind not in (2, 3):
        return None
    interpreter = any(struct.unpack(order + 'I', read(phoff + i * phentsize, 4))[0] == 3 for i in range(phnum))
    if kind == 2 or interpreter:
        return ['elf-executable']
    if not shnum:
        raise ValueError('shared object without section headers')
    sections = []
    for i in range(shnum):
        raw = read(shoff + i * shentsize, 64 if wide else 40)
        name, type_, flags, address, offset, size, link, info, align, entsize = struct.unpack(
            order + ('IIQQQQIIQQ' if wide else 'IIIIIIIIII'), raw)
        sections.append((type_, offset, size, link, entsize))

    def data(index):
        type_, offset, size, link, entsize = sections[index]
        return read(offset, size) if type_ != 8 else b''

    soname, symbols, versions = None, [], {}
    for type_, offset, size, link, entsize in sections:
        if type_ == 0x6ffffffd:  # SHT_GNU_verdef
            table, block, position = data(link), read(offset, size), 0
            while True:
                _, _, index, count, _, aux, following = struct.unpack_from(order + 'HHHHIII', block, position)
                if count:
                    versions[index] = _cstring(table, struct.unpack_from(order + 'I', block, position + aux)[0])
                if not following:
                    break
                position += following
    for type_, offset, size, link, entsize in sections:
        if type_ == 6:  # SHT_DYNAMIC
            table, block = data(link), read(offset, size)
            width = 16 if wide else 8
            for position in range(0, size - size % width, width):
                tag, value = struct.unpack_from(order + ('qQ' if wide else 'iI'), block, position)
                if tag == 0:
                    break
                if tag == 14:
                    soname = _cstring(table, value)
    symbol_versions = None
    for type_, offset, size, link, entsize in sections:
        if type_ == 0x6fffffff:  # SHT_GNU_versym
            block = read(offset, size)
            symbol_versions = struct.unpack(order + 'H' * (size // 2), block)
    for type_, offset, size, link, entsize in sections:
        if type_ != 11:  # SHT_DYNSYM
            continue
        table, block = data(link), read(offset, size)
        width = 24 if wide else 16
        for index in range(1, size // width):
            if wide:
                name, info, other, shndx, value, length = struct.unpack_from(order + 'IBBHQQ', block, index * width)
            else:
                name, value, length, info, other, shndx = struct.unpack_from(order + 'IIIBBH', block, index * width)
            binding, symbol_type = info >> 4, info & 0xf
            if shndx == 0 or binding not in (1, 2, 10) or (other & 3) not in (0, 3):
                continue
            version = ''
            if symbol_versions is not None and index < len(symbol_versions):
                ndx = symbol_versions[index]
                if (ndx & 0x7fff) in versions and (ndx & 0x7fff) > 1:
                    version = ('@' if ndx & 0x8000 else '@@') + versions[ndx & 0x7fff]
            symbols.append([_cstring(table, name) + version, symbol_type, binding,
                            length if symbol_type in (1, 6) else 0])
    return ['elf-shared', soname, sorted(symbols)]


def macho_interface(stream):
    """Return the interface of a thin 64-bit Mach-O file."""
    read = _Reader(stream).read
    _, _, _, filetype, ncmds, _, _, _ = struct.unpack('<IiiIIIII', read(0, 32))
    if filetype != 6:
        return ['macho-image', filetype]
    position, identity, symtab = 32, None, None
    for _ in range(ncmds):
        command, size = struct.unpack('<II', read(position, 8))
        if command == 0xd:  # LC_ID_DYLIB
            body = read(position, size)
            offset, _, _, compatibility = struct.unpack_from('<IIII', body, 8)
            identity = [body[offset:].split(b'\0', 1)[0].decode('utf-8', 'surrogateescape'), compatibility]
        elif command == 0x2:  # LC_SYMTAB
            symtab = struct.unpack('<IIII', read(position + 8, 16))
        position += size
    if identity is None:
        raise ValueError('Mach-O dylib without an install name')
    symbols = []
    if symtab is not None:
        symoff, nsyms, stroff, strsize = symtab
        table, block = read(stroff, strsize), read(symoff, nsyms * 16)
        for index in range(nsyms):
            name, kind = struct.unpack_from('<IB', block, index * 16)
            # External, not private, not a debugging entry, defined in a section or absolute.
            if kind & 0xe0 or not kind & 0x01 or kind & 0x10 or (kind & 0x0e) not in (0x0e, 0x02):
                continue
            symbols.append(_cstring(table, name))
    return ['macho-dylib', *identity, sorted(symbols)]


def file_interface(relative, stream, mode):
    """The interface of one regular file; the stream is checked by the caller."""
    text = relative.as_posix()
    if text.startswith(DOCUMENTATION):
        return ['documentation']
    stream.seek(0)
    magic = stream.read(4)
    if magic == b'\x7fELF':
        interface = elf_interface(stream)
        if interface is not None:
            return interface
    elif magic == b'\xcf\xfa\xed\xfe':
        return macho_interface(stream)
    stream.seek(0)
    sha = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1 << 20), b''):
        sha.update(chunk)
    return ['content', sha.hexdigest(), mode & 0o111]


def package_interface(name, contents, build, open_file, read_link, scripts=b''):
    """Return the interface fingerprint of a registered package.

    open_file(relative) returns a seekable binary stream and its mode;
    read_link(relative) returns a link target. The MD5 recorded for each
    file is verified before the file is used.
    """
    base, separator, version = name.rpartition('-')
    if not base or not separator or not re.fullmatch(r'[0-9][A-Za-z0-9._+~]*', version):
        raise ValueError('unknown package base/version: ' + name)
    lines = contents.decode().splitlines()
    if [line for line in lines if line.startswith('@name ')] != ['@name ' + name]:
        raise ValueError('different provider identity')
    records = []
    ignored = False
    for i, item in enumerate(lines):
        if ignored:
            ignored = False
            if item not in METADATA:
                raise ValueError('unclassified ignored package file: ' + item)
            continue
        if item == '@ignore':
            ignored = True
            continue
        if item.startswith('@'):
            if item.startswith('@cwd '):
                records.append(item)
            continue
        relative = PurePosixPath(item)
        if relative.is_absolute() or '..' in relative.parts or i + 1 == len(lines):
            raise ValueError('unsupported package file entry: ' + item)
        checksum = lines[i + 1]
        if checksum.startswith('@comment Symlink:'):
            target = checksum.removeprefix('@comment Symlink:')
            if read_link(relative) != target:
                raise ValueError('installed symlink differs from registered package: ' + item)
            records.append([item, 'link', target])
            continue
        if not re.fullmatch(r'@comment MD5:[0-9a-f]{32}', checksum):
            raise ValueError('package file has no recorded checksum: ' + item)
        stream, mode = open_file(relative)
        with stream:
            md5 = hashlib.md5(usedforsecurity=False)
            for chunk in iter(lambda: stream.read(1 << 20), b''):
                md5.update(chunk)
            if md5.hexdigest() != checksum.removeprefix('@comment MD5:'):
                raise ValueError('installed file differs from registered package: ' + item)
            records.append([item, file_interface(relative, stream, mode)])
    abi = sorted(line for line in build.splitlines() if line.startswith(ABI_FIELDS))
    # A package with an executable is keyed by its full name as well.
    tool = any(isinstance(record, list) and record[1] in (['elf-executable'], ['macho-image', 2])
               for record in records)
    return [base, digest(encoded([SCHEMA, name if tool else base, records, abi, digest(scripts)]))]


def installed_stamps(prefix, contents):
    """Bind a per-pass memo to the actual file identities in this installation."""
    stamps = []
    ignored = False
    for line in contents.decode().splitlines():
        if ignored:
            ignored = False
            continue
        if line == '@ignore':
            ignored = True
        if line.startswith('@'):
            continue
        relative = PurePosixPath(line)
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('unsafe registered path')
        path = prefix / relative
        if not path.parent.resolve(strict=True).is_relative_to(prefix):
            raise ValueError('registered path outside installed prefix')
        status = path.lstat()
        stamps.append((line, status.st_dev, status.st_ino, status.st_mode, status.st_size,
                       status.st_mtime_ns, status.st_ctime_ns))
    return stamps


def installed_interface(db, name, cache=None):
    """The interface of the package NAME installed in the database DB.

    The installed files are under the parent of DB, the prefix that the
    package's @cwd names inside a sysroot or on the host.
    """
    contents = (db / name / '+CONTENTS').read_bytes()
    build = (db / name / '+BUILD_INFO').read_text()
    prefix = db.parent.resolve(strict=True)
    cwd = sorted({line[5:] for line in contents.decode().splitlines() if line.startswith('@cwd ')})
    if len(cwd) != 1 or not str(prefix).endswith(cwd[0].rstrip('/')):
        raise ValueError(name + ': installed prefix differs from its registration')
    scripts = b''.join((db / name / script).read_bytes() for script in ('+INSTALL', '+DEINSTALL')
                       if (db / name / script).is_file())

    def open_file(relative):
        path = prefix / relative
        if path.is_symlink() or not path.resolve(strict=True).is_relative_to(prefix) or not path.is_file():
            raise ValueError('unknown installed file location: ' + str(relative))
        stream = path.open('rb')
        return stream, os.fstat(stream.fileno()).st_mode

    def read_link(relative):
        path = prefix / relative
        if not path.parent.resolve(strict=True).is_relative_to(prefix):
            raise ValueError('registered link outside installed prefix')
        return os.readlink(path)

    stamps = installed_stamps(prefix, contents)
    memo = None
    if cache is not None:
        memo = cache / digest(encoded([SCHEMA, str(prefix), name, digest(contents), digest(build.encode()),
                                       digest(scripts), stamps]))
        if memo.is_file():
            return json.loads(memo.read_text())
    interface = package_interface(name, contents, build, open_file, read_link, scripts)
    if stamps != installed_stamps(prefix, contents):
        raise ValueError('provider changed during input inspection')
    if memo is not None:
        cache.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w', dir=cache, delete=False) as stream:
            json.dump(interface, stream)
        os.replace(stream.name, memo)
    return interface


def provider_key(resolved, target_db, host_db, native=False, cache=None):
    """Hash the interfaces of every resolved provider with its dependency kind."""
    rows = set()
    memo = {}
    for row in resolved.read_text().splitlines():
        kind, pattern, name = row.split()
        if kind not in ('bootstrap', 'tool', 'build', 'full', 'indirect-build', 'indirect-full', 'test') or \
                not re.fullmatch(r'[A-Za-z0-9_+.,@%-][A-Za-z0-9_+.,@%-]*', name):
            raise ValueError('invalid resolved provider')
        db = host_db if native or kind in ('bootstrap', 'tool') else target_db
        if not db.is_absolute():
            raise ValueError('missing selected pkgdb')
        if (db, name) not in memo:
            memo[db, name] = installed_interface(db, name, cache)
        # The resolver owns version patterns; archive validation compares
        # the required @pkgdep separately from the consumed provider files.
        rows.add(encoded([kind, memo[db, name]]))
    return digest(b'\n'.join(sorted(rows)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n', 1)[0])
    parser.add_argument('resolved', type=Path)
    parser.add_argument('target_db', type=Path)
    parser.add_argument('host_db', type=Path)
    parser.add_argument('--native', action='store_true')
    parser.add_argument('--cache', type=Path)
    args = parser.parse_args()
    try:
        print(provider_key(args.resolved, args.target_db, args.host_db, args.native, args.cache))
    except (OSError, ValueError, KeyError, struct.error) as error:
        sys.exit(str(error))
