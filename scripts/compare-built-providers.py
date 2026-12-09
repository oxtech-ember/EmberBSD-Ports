#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Compare the consumer-visible payload of two locally built pkgsrc archives."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cross_bulk_provider import package_interface


def inspect(path):
    metadata = {}
    files = {}
    with tarfile.open(path, 'r|*') as archive:
        for item in archive:
            name = PurePosixPath(item.name)
            if name.is_absolute() or '..' in name.parts or not name.parts:
                raise ValueError('invalid package member path')
            key = name.as_posix()
            if name.name.startswith('+') and len(name.parts) == 1:
                if key in metadata or not item.isfile() or item.size > 16 * 1024 * 1024:
                    raise ValueError('invalid package metadata: ' + key)
                metadata[key] = archive.extractfile(item).read()
                continue
            if key in files:
                raise ValueError('duplicate package member: ' + key)
            attributes = (item.mode, item.uid, item.gid, item.uname, item.gname)
            if item.isfile():
                sha = hashlib.sha256()
                stream = archive.extractfile(item)
                for block in iter(lambda: stream.read(1 << 20), b''):
                    sha.update(block)
                payload = ('file', sha.hexdigest())
            elif item.issym():
                payload = ('symlink', item.linkname)
            elif item.isdir():
                payload = ('directory',)
            else:
                raise ValueError('unsupported package member: ' + key)
            files[key] = (attributes, payload, {k: v for k, v in item.pax_headers.items()
                                                if k not in ('mtime', 'atime', 'ctime', 'path', 'linkpath')})

    def open_file(relative):
        member = members.get(relative.as_posix())
        if member is None or not member.isfile():
            raise ValueError('archive lacks registered file: ' + str(relative))
        return archive.extractfile(member), member.mode

    def read_link(relative):
        entry = files.get(str(relative))
        if entry is None or entry[1][0] != 'symlink':
            raise ValueError('archive link differs from registered contents: ' + str(relative))
        return entry[1][1]

    contents = metadata.get('+CONTENTS', b'')
    names = [line[6:] for line in contents.decode().splitlines() if line.startswith('@name ')]
    if len(names) != 1 or not names[0]:
        raise ValueError('missing or ambiguous package identity')
    if '+BUILD_INFO' not in metadata:
        raise ValueError('missing package build info')
    scripts = b''.join(metadata.get(name, b'') for name in ('+INSTALL', '+DEINSTALL'))
    with tarfile.open(path, 'r:*') as archive:
        members = {PurePosixPath(item.name).as_posix(): item for item in archive.getmembers()}
        identity = package_interface(names[0], contents, metadata['+BUILD_INFO'].decode(),
                                     open_file, read_link, scripts)
    # Installation hooks and extra package administration records can affect
    # the installed payload even when every archived program is unchanged.
    informational = {'+CONTENTS', '+BUILD_INFO', '+BUILD_VERSION', '+COMMENT', '+DESC',
                     '+SIZE_PKG', '+SIZE_ALL'}
    controls = {key: hashlib.sha256(value).hexdigest() for key, value in metadata.items()
                if key not in informational}
    return names[0], identity, files, controls


def compare(before, after):
    old, old_interface, old_files, old_controls = inspect(before)
    new, new_interface, new_files, new_controls = inspect(after)
    changed = sorted(name for name in old_files.keys() | new_files.keys()
                     if old_files.get(name) != new_files.get(name))
    same = old_interface == new_interface and not changed and old_controls == new_controls
    return dict(before=old, after=new, same_provider_inputs=same, changed_files=changed,
                package_interface_changed=old_interface != new_interface,
                installation_controls_changed=old_controls != new_controls)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.before, args.after), indent=2))
    except (OSError, UnicodeError, ValueError, EOFError, tarfile.TarError) as exc:
        parser.exit(1, 'cannot establish package equivalence: ' + str(exc) + '\n')
