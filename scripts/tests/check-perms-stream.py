# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Check permission input paths with the Ports makefile and a real SDK shell."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PATCH = ROOT / 'profiles/common-build-tools/patches/pkgsrc-check-perms-stream.patch'


def exercise(prefix, source, directory):
    tools = directory / 'bin'
    tools.mkdir()
    for tool in ('cat', 'sort', 'sed', 'printf'):
        (tools / tool).symlink_to(prefix / 'bin' / ('g' + tool))
    env = dict(os.environ, PATH=str(tools) + ':' + str(prefix / 'bin'), LC_ALL='C')
    for name in ('MAKEFLAGS', 'MAKECONF', 'MAKEOBJDIR', 'MAKEOBJDIRPREFIX', 'MFLAGS'):
        env.pop(name, None)
    rule = directory / 'mk/check/check-perms.mk'
    rule.parent.mkdir(parents=True)
    shutil.copyfile(source / 'mk/check/check-perms.mk', rule)
    if '_PKG_PERMS_ROOT' not in rule.read_text():
        subprocess.run([prefix / 'bin/gpatch', '-f', '-p1', '-F0'], cwd=directory,
                       input=PATCH.read_bytes(), check=True, env=env)
    (directory / 'Makefile').write_text(f""".SHELL: name=sh path={prefix}/bin/mksh
RUN= @
STEP_MSG= :
PKGNAME= test-1
CHECK_PERMS= yes
HOST_PKG_INFO= {prefix}/bin/gtrue
PREFIX= /usr/pkg
DESTDIR= /sample stage
AWK= {prefix}/bin/nawk
PKG_FILELIST_CMD= cat paths
.include "mk/check/check-perms.mk"
_CHECK_PERMS_CMD= cat
_CHECK_PERMS_FLAGS=
""")

    def run(skip, *options):
        return subprocess.check_output([prefix / 'bin/bmake', '-r', *options,
                                        'CHECK_PERMS_SKIP=' + skip, '_check-perms'],
                                       cwd=directory, env=env, text=True)

    paths = ['share/b dir/file', r'share/a\log', 'bin/z', 'bin/a', 'man/1/doc']
    (directory / 'paths').write_text(''.join('/usr/pkg/' + item + '\n' for item in paths))
    # The fast path must dispatch the whole list without a per-file shell loop.
    command = run('', '-n')
    assert 'while read file' not in command and 'printf ' not in command
    common = ['/usr/pkg/bin/a', '/usr/pkg/bin', '/usr/pkg', '/usr', '']
    expected = common + ['/usr/pkg/bin/z', '/usr/pkg/man/1/doc', '/usr/pkg/man/1',
                         '/usr/pkg/man', r'/usr/pkg/share/a\log', '/usr/pkg/share',
                         '/usr/pkg/share/b dir/file', '/usr/pkg/share/b dir']

    def checked(entries):
        return ['/sample stage' + p for p in entries]

    assert run('').splitlines() == checked(expected)
    assert run('man/* /usr/pkg/bin/z').splitlines() == checked(common + expected[9:])
    (directory / 'paths').write_text('')
    assert not run('')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host-prefix', type=Path, required=True)
    parser.add_argument('--pkgsrc', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        exercise(args.host_prefix.resolve(), args.pkgsrc.resolve(), Path(folder))
