#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Fingerprint the installed providers of one package.

For tool and bootstrap dependencies, use the installed files, symbolic
links and execute bits. Ignore documentation content. A version change
alone keeps the key. For other dependencies, use the following interfaces.

* each ELF shared object: its SONAME and its exported dynamic symbols with
  their versions, types and bindings, and the sizes of exported data;
* each Mach-O dylib: its install name, compatibility version and exported
  symbols;
* executables: their paths, plus their content and
  execute bits when they can run during a native build;
* public headers (include/ and *.h): their C tokens, without comments,
  whitespace and the values of object-like version macros;
* pkg-config files, libtool archives and CMake files: their statements,
  without comment lines, and without the libtool current, age and revision;
* every other file (static libraries, objects, data): its full content and
  execute bits; documentation (share/doc, man, info, gtk-doc, locale):
  nothing;
* symbolic links: their targets.

All roles include the package base name, the ABI fields of +BUILD_INFO
(ABI, OPSYS, OS_VERSION, MACHINE_ARCH, OBJECT_FMT, LOCALBASE, PKGPATH,
PROVIDES) and the install scripts.

Outside the exact tool payload, the package's own version in paths, link
targets, PROVIDES and text content is replaced by a token, and so are the
minor numbers of a shared object file name after its major (libfoo.so.1.2.3
is libfoo.so.1, libfoo.1.2.3.dylib is libfoo.1.dylib); the SONAME itself is
kept. Every registered file is checked against its recorded MD5 checksum
first; a difference is an error.
"""
import argparse
import errno
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tempfile

SCHEMA = 'provider-interface-v3'
ABI_FIELDS = ('ABI=', 'LOCALBASE=', 'OPSYS=', 'OS_VERSION=', 'MACHINE_ARCH=', 'OBJECT_FMT=', 'PKGPATH=',
              'PROVIDES=')
DOCUMENTATION = ('share/doc/', 'share/man/', 'man/', 'share/info/', 'info/', 'share/gtk-doc/',
                 'share/locale/')
METADATA = ('+COMMENT', '+DESC', '+BUILD_VERSION', '+BUILD_INFO', '+SIZE_PKG', '+SIZE_ALL',
            '+DISPLAY', '+MTREE_DIRS', '+INSTALL', '+DEINSTALL', '+REQUIRED_BY', '+PRESERVE', '+INSTALLED_INFO')


DEVELOPMENT = ('.pc', '.la', '.cmake')
HEADERS = ('.h', '.hh', '.hpp', '.hxx', '.inl')
SHARED_MINOR = re.compile(rb'(\.so\.[0-9]+)(?:\.[0-9]+)+(?![0-9A-Za-z])|(\.[0-9]+)(?:\.[0-9]+)+(\.dylib)(?![0-9A-Za-z])')
C_TOKEN = re.compile(rb'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.S)
VERSION_MACRO = re.compile(rb'^(#\s*define\s+(\w+))(?:\s.*)?$', re.M)
VERSION_NAME = re.compile(rb'(?i:version)|_VER(?:_|$)')
LIBTOOL_NUMBERS = re.compile(rb'^(current|age|revision)=')
TOKEN = b'@VERSION@'


def own_version(name):
    """The version of a package name without its nb revision, as bytes."""
    return re.sub(r'nb[0-9]+$', '', name.rpartition('-')[2]).encode()


def unversioned(data, version):
    """Replace the package's own version and shared object minor numbers by tokens."""
    # Most resource files contain no library names. Skip both regular
    # expressions when their required literals are absent.
    if b'.so.' in data or b'.dylib' in data:
        data = SHARED_MINOR.sub(lambda m: m.group(1) or m.group(2) + m.group(3), data)
    # A short number without a dot (a single release counter) would match
    # unrelated numbers; such a version stays in the interface.
    if (b'.' in version or len(version) >= 4) and version in data:
        data = re.sub(rb'(?<![0-9A-Za-z.])' + re.escape(version) + rb'(?![0-9A-Za-z]|\.[0-9])', TOKEN, data)
    return data


def _statements(lines):
    return b'\n'.join(line for line in (b' '.join(line.split()) for line in lines) if line)


def text_interface(relative, data, version):
    """The interface of a text file: development files by their statements."""
    text = relative.as_posix()
    if '/include/' in '/' + text or text.endswith(HEADERS):
        data = C_TOKEN.sub(lambda m: b' ' if m.group(0)[:1] == b'/' else m.group(0), data)
        data = _statements(data.split(b'\n'))
        data = VERSION_MACRO.sub(lambda m: m.group(1) + b' ' + TOKEN
                                 if VERSION_NAME.search(m.group(2)) and b'ABI' not in m.group(2).upper()
                                 else m.group(0), data)
    elif text.endswith(DEVELOPMENT):
        data = _statements(line for line in data.split(b'\n')
                           if not line.lstrip().startswith(b'#')
                           and not (text.endswith('.la') and LIBTOOL_NUMBERS.match(line)))
    return unversioned(data, version)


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


def file_record(item, stream, mode, version, *, role, expected):
    """Verify one payload and reuse the same bytes for the interface."""
    relative = PurePosixPath(item)
    tool = role == 'tool' and not item.startswith(DOCUMENTATION)
    document = not tool and relative.as_posix().startswith(DOCUMENTATION)
    head = stream.read(1 << 16)
    md5 = hashlib.md5(head, usedforsecurity=False)
    payload = None
    if document or tool or b'\0' in head:
        if not document:
            payload = hashlib.sha256(head)
        for chunk in iter(lambda: stream.read(1 << 20), b''):
            md5.update(chunk)
            if payload is not None:
                payload.update(chunk)
    else:
        rest = stream.read()
        md5.update(rest)
        data = head + rest
        del rest
    if md5.hexdigest() != expected:
        raise ValueError('installed file differs from registered package: ' + item)
    if tool:
        return [item, 'tool-content', payload.hexdigest(), mode & 0o111]
    path = unversioned(item.encode(), version).decode('utf-8', 'surrogateescape')
    if document:
        return [path, ['documentation']]

    # Parse only verified images. Read their interface tables by offset.
    magic = head[:4]
    interface = None
    if magic == b'\x7fELF':
        interface = elf_interface(stream)
    elif magic == b'\xcf\xfa\xed\xfe':
        interface = macho_interface(stream)
    # Native generators need a content hash.
    if interface is not None and not (role == 'native' and interface in (['elf-executable'], ['macho-image', 2])):
        return [path, interface]
    if payload is None:
        if b'\0' not in data and not (role == 'native' and magic.startswith(b'#!')):
            data = text_interface(relative, data, version)
        payload = hashlib.sha256(data)
    return [path, ['content', payload.hexdigest(), mode & 0o111]]


def package_records(name, contents, build, open_file, read_link, scripts=b'', *, role):
    """Return the interface records of a registered package.

    open_file(relative) returns a seekable binary stream and its mode;
    read_link(relative) returns a link target. The MD5 recorded for each
    file is verified before the file is used. The role selects the exact
    tool payload or a native or target library interface.
    """
    if role not in ('target', 'native', 'tool'):
        raise ValueError('invalid provider role')
    base, separator, version = name.rpartition('-')
    if not base or not separator or not re.fullmatch(r'[0-9][A-Za-z0-9._+~]*', version):
        raise ValueError('unknown package base/version: ' + name)
    lines = contents.decode().splitlines()
    if [line for line in lines if line.startswith('@name ')] != ['@name ' + name]:
        raise ValueError('different provider identity')
    version = own_version(name)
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
            if role == 'tool':
                records.append([item, 'link', target])
                continue
            records.append([unversioned(item.encode(), version).decode('utf-8', 'surrogateescape'), 'link',
                            unversioned(target.encode(), version).decode('utf-8', 'surrogateescape')])
            continue
        if not re.fullmatch(r'@comment MD5:[0-9a-f]{32}', checksum):
            raise ValueError('package file has no recorded checksum: ' + item)
        stream, mode = open_file(relative)
        with stream:
            records.append(file_record(item, stream, mode, version, role=role,
                                       expected=checksum.removeprefix('@comment MD5:')))
    abi = sorted(unversioned(line.encode(), version).decode('utf-8', 'surrogateescape')
                 for line in build.splitlines() if line.startswith(ABI_FIELDS))
    return dict(base=base, records=sorted(records, key=encoded), abi=abi,
                scripts=digest(scripts))


def package_interface(name, contents, build, open_file, read_link, scripts=b'', *, role):
    """Return the interface fingerprint of a registered package (see package_records)."""
    record = package_records(name, contents, build, open_file, read_link, scripts, role=role)
    return [record['base'], digest(encoded([SCHEMA, record['base'], record['records'], record['abi'],
                                            record['scripts']]))]


def installed_stamps(prefix, contents):
    """Check each parent once per scan and each registered file on every lookup."""
    stamps = []
    parents = set()
    ignored = False
    for line in contents.decode().splitlines():
        if ignored:
            ignored = False
            continue
        if line == '@ignore':
            ignored = True
        if line.startswith('@'):
            continue
        if line.startswith('/') or '..' in line.split('/'):
            raise ValueError('unsafe registered path')
        parent = line.rpartition('/')[0]
        if parent not in parents:
            if not (prefix / parent).resolve(strict=True).is_relative_to(prefix):
                raise ValueError('registered path outside installed prefix')
            parents.add(parent)
        status = os.lstat(os.path.join(prefix, line))
        stamps.append((line, status.st_dev, status.st_ino, status.st_mode, status.st_size,
                       status.st_mtime_ns, status.st_ctime_ns))
    return stamps


def read_local_record(path, limit):
    """Read a bounded regular file. An incomplete or invalid entry is a miss."""
    def open_record(name, flags):
        return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)

    try:
        with open(path, 'rb', opener=open_record) as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                return None
            value = stream.read(limit + 1)
            return value if len(value) <= limit else None
    except OSError:
        return None


def cached_fingerprint(path, signature):
    value = read_local_record(path, 130)
    if not value or not re.fullmatch(rb'[0-9a-f]{64} [0-9a-f]{64}\n', value):
        return None
    fingerprint, check = value.decode('ascii').split()
    if digest(encoded([signature, fingerprint])) == check:
        return fingerprint
    return None


def write_local_record(memo, text):
    with tempfile.NamedTemporaryFile(mode='w', dir=memo.parent, delete=False) as stream:
        try:
            stream.write(text)
            stream.close()
            os.replace(stream.name, memo)
        finally:
            Path(stream.name).unlink(missing_ok=True)


def save_fingerprint(memo, signature, fingerprint):
    check = digest(encoded([signature, fingerprint]))
    write_local_record(memo, f'{fingerprint} {check}\n')


def installed_interface(db, name, cache=None, *, role, retry=True):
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
        try:
            return os.readlink(path)
        except OSError as error:
            # A case-insensitive volume can merge a manual page with its
            # case-only alias. Require the registered file, the same inode
            # and one directory entry. package_records checks the target
            # spelling and verifies the regular file's checksum.
            if (error.errno != errno.EINVAL or
                    not relative.as_posix().startswith(('man/', 'share/man/')) or
                    not stat.S_ISREG(path.lstat().st_mode)):
                raise
            names = [name for name in os.listdir(path.parent)
                     if name.casefold() == path.name.casefold()]
            if len(names) != 1 or names[0] == path.name:
                raise
            actual = relative.with_name(names[0])
            if (b'\n' + actual.as_posix().encode() + b'\n@comment MD5:' not in contents or
                    not path.samefile(prefix / actual)):
                raise
            return actual.name

    stamps = installed_stamps(prefix, contents)
    memo = None
    if cache is not None:
        # One slot per installed package base and role. Keep all local
        # paths and file identities out of the portable reuse key.
        base = name.rpartition('-')[0]
        slot = digest(encoded([str(db), str(prefix), base, role]))
        memo = cache / slot
        signature = digest(encoded([SCHEMA, slot, name, digest(contents), digest(build.encode()),
                                    digest(scripts), stamps]))
        fingerprint = cached_fingerprint(memo, signature)
        if fingerprint is not None:
            return [base, fingerprint]
    interface = package_interface(name, contents, build, open_file, read_link, scripts, role=role)
    if stamps != installed_stamps(prefix, contents):
        # Parallel builds can update file stamps while we read a large tool.
        # Start from the database again. Never cache the interrupted read.
        if retry:
            return installed_interface(db, name, cache, role=role, retry=False)
        raise ValueError(name + ': provider changed during input inspection')
    if memo is not None:
        cache.mkdir(parents=True, exist_ok=True)
        save_fingerprint(memo, signature, interface[1])
    return interface


def providers(text, target_db, host_db, native=False):
    for row in text.splitlines():
        kind, pattern, name = row.split()
        if kind not in ('bootstrap', 'tool', 'build', 'full', 'indirect-build', 'indirect-full', 'test') or \
                not re.fullmatch(r'[A-Za-z0-9_+.,@%-][A-Za-z0-9_+.,@%-]*', name):
            raise ValueError('invalid resolved provider')
        role = 'native' if native else 'target'
        if kind in ('bootstrap', 'tool'):
            role = 'tool'
        db = target_db if role == 'target' else host_db
        if not db.is_absolute():
            raise ValueError('missing selected pkgdb')
        yield kind, db, name, role


def file_stamp(path):
    info = path.stat()
    return (str(path), info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def resolution_signature(text, context, target_db, host_db, started=None):
    # A different package can become the best match. Watch both sets of
    # registered names, plus in-place changes to the selected registrations.
    if not target_db.is_absolute() or not host_db.is_absolute():
        raise ValueError('missing resolver database')
    paths = {target_db, host_db, Path(__file__)}
    for _, db, name, _ in providers(text, target_db, host_db):
        paths.update((db / name, db / name / '+BUILD_INFO', db / name / '+CONTENTS'))
    stamps = [file_stamp(p) for p in sorted(paths)]
    if started is not None and any(stamp[-1] >= started for stamp in stamps):
        return None
    return digest(encoded([context, stamps, text]))


def save_resolution(cache, text, context, target_db, host_db, started):
    signature = resolution_signature(text, context, target_db, host_db, started)
    if signature is not None:
        write_local_record(cache, signature + '\n' + text)


def restore_resolution(cache, context, target_db, host_db):
    try:
        record = read_local_record(cache, 1 << 20)
        if not record:
            return None
        signature, text = record.decode().split('\n', 1)
        if signature != resolution_signature(text, context, target_db, host_db):
            return None
        return text
    except (OSError, ValueError):
        return None


def provider_key(text, target_db, host_db, native=False, cache=None):
    """Hash the interfaces of every resolved provider with its dependency kind."""
    rows = set()
    memo = {}
    for kind, db, name, role in providers(text, target_db, host_db, native):
        key = (db, name, role)
        if key not in memo:
            memo[key] = installed_interface(db, name, cache, role=role)
        # The resolver owns version patterns; archive validation compares
        # the required @pkgdep separately from the consumed provider files.
        rows.add(encoded([kind, memo[key]]))
    return digest(b'\n'.join(sorted(rows)))


def source_keys(providers, *, standalone=False, producer=None, recipe=None):
    """Keep the provider record and the published reuse key byte-compatible."""
    if standalone:
        providers = 'standalone-' + providers
    elif producer:
        verified, current = producer
        record = verified.read_bytes()
        if not record or record != current.read_bytes():
            raise ValueError('shared source receipt differs from its verified producer')
        # Bind the producer name, archive, recipe and provider interfaces.
        providers = 'stage-' + digest(providers.encode() + b'\n' + record.rstrip(b'\n') + b'\n')
    if recipe is None:
        return providers
    key = digest(f'cross-bulk-reuse-key-v1\n{recipe}\n{providers}\n'.encode())
    return f'{providers} {key}'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n', 1)[0])
    parser.add_argument('resolved', type=Path)
    parser.add_argument('target_db', type=Path)
    parser.add_argument('host_db', type=Path)
    parser.add_argument('--native', action='store_true')
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--recipe', help='also print the reuse key for this recipe digest')
    stage = parser.add_mutually_exclusive_group()
    stage.add_argument('--standalone', action='store_true')
    stage.add_argument('--producer', type=Path, nargs=2, metavar=('VERIFIED', 'CURRENT'))
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--restore-resolution', type=Path)
    selection.add_argument('--save-resolution', type=Path)
    parser.add_argument('--context')
    parser.add_argument('--started', type=Path)
    args = parser.parse_args()
    try:
        if (args.restore_resolution or args.save_resolution) and (not args.context or args.native):
            parser.error('use the target resolver with a build context')
        if args.restore_resolution:
            text = restore_resolution(args.restore_resolution, args.context, args.target_db, args.host_db)
            if text is None:
                sys.exit(1)
            # Archive checks also consume this exact resolver answer.
            args.resolved.write_text(text)
        else:
            text = args.resolved.read_text()
        if args.save_resolution:
            if not args.started:
                parser.error('--save-resolution requires --started')
            try:
                save_resolution(args.save_resolution, text, args.context, args.target_db, args.host_db,
                                args.started.stat().st_mtime_ns)
            except (OSError, ValueError) as error:
                # The optional local memo cannot prevent fingerprinting a fresh answer.
                print(f'Cannot save resolver answer: {error}', file=sys.stderr)
        providers_key = provider_key(text, args.target_db, args.host_db, args.native, args.cache)
        print(source_keys(providers_key, standalone=args.standalone, producer=args.producer, recipe=args.recipe))
    except (OSError, ValueError, KeyError, struct.error) as error:
        sys.exit(str(error))
