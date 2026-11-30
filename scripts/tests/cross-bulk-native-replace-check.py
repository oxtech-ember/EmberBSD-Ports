#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Test the native package replacement CLI with the selected SDK package tools."""

import io
from pathlib import Path
import subprocess
import sys
import tarfile


def archive(path, name, prefix, providers):
    contents = f'@name {name}\n@cwd {prefix}\n'
    contents += ''.join(provider + '\n' for provider, _ in providers)
    build_info = ''.join(f'PROVIDES={prefix}/{provider}\n' for provider, _ in providers)
    with tarfile.open(path, 'w:gz') as output:
        for member_name, data in (('+CONTENTS', contents.encode()),
                                  ('+BUILD_INFO', build_info.encode())):
            info = tarfile.TarInfo(member_name)
            info.size = len(data)
            output.addfile(info, io.BytesIO(data))
        for provider, data in providers:
            info = tarfile.TarInfo(provider)
            if isinstance(data, str):
                info.type = tarfile.SYMTYPE
                info.linkname = data
                output.addfile(info)
            else:
                info.size = len(data)
                info.mode = 0o755
                output.addfile(info, io.BytesIO(data))


def main():
    if len(sys.argv) != 4:
        raise SystemExit('Usage: cross-bulk-native-replace-check.py SDK_SOURCE HOST_PREFIX NEW_OUTPUT')
    sdk, host = Path(sys.argv[1]).resolve(strict=True), Path(sys.argv[2]).resolve(strict=True)
    output = Path(sys.argv[3])
    if not output.is_absolute() or output.exists():
        raise SystemExit('NEW_OUTPUT must be an unused absolute path')
    output.mkdir(parents=True)
    sys.path.insert(0, str(sdk / 'tests'))
    from test_darwin_runtime import macho

    prefix, database = output / 'prefix', output / 'pkgdb'
    prefix.mkdir()
    database.mkdir()
    old, consumer = 'libexample-1.0', 'consumer-1.0'
    stable, old_file, new_file = 'lib/libexample.1.dylib', 'lib/libexample.1.0.dylib', 'lib/libexample.1.1.dylib'
    contents = f'@name {old}\n@cwd {prefix}\n{stable}\n{old_file}\n'
    contents += f'@name {consumer}\n@cwd {prefix}\n@pkgdep libexample>=1.0\nbin/consumer\n'
    old_db = database / old
    old_db.mkdir()
    (old_db / '+CONTENTS').write_text(contents.split(f'@name {consumer}')[0])
    (old_db / '+BUILD_INFO').write_text(
        f'PROVIDES={prefix}/{stable}\nPROVIDES={prefix}/{old_file}\n')
    (old_db / '+REQUIRED_BY').write_text(consumer + '\n')
    consumer_db = database / consumer
    consumer_db.mkdir()
    (consumer_db / '+CONTENTS').write_text(contents[contents.index(f'@name {consumer}'):])
    (consumer_db / '+BUILD_INFO').write_text('')
    dylib = macho(0x180000000, install_name='@rpath/libexample.1.dylib')
    (prefix / old_file).parent.mkdir()
    (prefix / old_file).write_bytes(dylib)
    (prefix / stable).symlink_to('libexample.1.0.dylib')
    binary = prefix / 'bin/consumer'
    binary.parent.mkdir()
    binary.write_bytes(macho(0x100000000, loads=((0xc, '@rpath/libexample.1.dylib'),)))

    good = output / 'libexample-2.0-good.tgz'
    bad = output / 'libexample-2.0-bad.tgz'
    archive(good, 'libexample-2.0', str(prefix),
            [(stable, 'libexample.1.1.dylib'),
             (new_file, macho(0x180000000, install_name='@rpath/libexample.1.dylib'))])
    archive(bad, 'libexample-2.0', str(prefix), [])
    helper = Path(__file__).resolve().parents[1] / 'cross-bulk-native-replace-check.py'

    def invoke(candidate):
        return subprocess.run([
            sys.executable, '-B', '-E', '-S', str(helper), '--sdk-source', str(sdk),
            '--host-prefix', str(host), '--prefix', str(prefix), '--pkgdb', str(database),
            '--old-package', old, '--new-package', 'libexample-2.0', '--archive', str(candidate)],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)

    accepted = invoke(good)
    if accepted.returncode != 0:
        raise SystemExit('SDK-compatible versioned replacement should pass: ' + accepted.stdout)
    refused = invoke(bad)
    if refused.returncode != 1 or 'replacement removes library providers' not in refused.stdout:
        raise SystemExit('replacement used by a consumer must fail: ' + refused.stdout)
    print('PASS: normal SDK package update check accepts compatible replacement and refuses a loaded removal')


if __name__ == '__main__':
    main()
