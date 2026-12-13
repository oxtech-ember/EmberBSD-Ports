#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Test a native Bash in a moved SDK. Do not change the installed prefix."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def run(shell, command, *, env=None, options=(), argv0=None, status=0):
    result = subprocess.run([argv0 or shell, *options, '--noprofile', '--norc', '-c', command],
                            executable=shell, env={} if env is None else env, capture_output=True,
                            text=True, encoding='utf-8', errors='replace', timeout=60)
    check(result.returncode == status, f'{shell}: exit {result.returncode}: {result.stderr}')
    return result


def defaults(shell, root, argv0=None):
    result = run(shell, 'printf "%s\\n" "$PATH"', argv0=argv0)
    entries = result.stdout.rstrip('\n').split(':')
    check('' not in entries and '.' not in entries, 'unsafe empty or working directory in PATH')
    for subdir in ('bin', 'sbin'):
        check(entries.count(str(root / subdir)) == 1, f'missing or repeated {subdir} in {entries}')
    if os.geteuid() == 0:
        check(entries.index('/bin') < entries.index(str(root / 'bin')), 'root must prefer system tools')
    else:
        check(entries[:2] == [str(root / 'bin'), str(root / 'sbin')], 'wrong SDK search order')
    return entries


def probe(root, work, forbidden, locale, client):
    shell = root / 'bin/bash'
    entries = defaults(shell, root)
    data = shell.read_bytes()
    metadata = (root / 'lib/bash/Makefile.inc').read_text()
    fields = dict(line.split(' = ', 1) for line in metadata.splitlines() if ' = ' in line)
    check(fields.get('BUILD_DIR') == '.', 'loadables use the producer build directory')
    check(fields.get('INSTALL') == 'bsdinstall -c', 'loadables use producer install settings')
    for key in ('INSTALL_PROGRAM', 'INSTALL_SCRIPT', 'INSTALL_DATA'):
        check(fields.get(key, '').startswith('$(INSTALL) -m '), f'{key} bypasses the SDK installer')
    for old in forbidden:
        check(str(old) not in metadata, f'loadable metadata contains {old}')
        check(os.fsencode(old) not in data, f'compiled producer path: {old}')
        check(not any(Path(entry).is_relative_to(old) for entry in entries), f'old PATH: {old}')
    for value in ('', '/explicit/bin:/explicit/sbin'):
        result = run(shell, 'printf "%s" "$PATH"', env={'PATH': value})
        check(result.stdout == value, 'Bash replaced an explicit PATH')
    defaults(shell, root, argv0='-bash')
    alias = work / 'alias'
    alias.symlink_to(shell)
    defaults(alias, root)

    if client:
        found = run(shell, 'type -P ember-sdk; type -P pkg_admin').stdout.splitlines()
        check(found == [str(root / 'bin/ember-sdk'), str(root / 'sbin/pkg_admin')],
              f'Bash selected external tools: {found}')
        installed = json.loads(run(shell, 'ember-sdk installed').stdout)
        check(installed.get('repositories'), 'client returned no repositories')

    # A separate prefix owns the test debugger and catalogs. The real library
    # provider remains in the moved SDK. Neither test needs an installed bashdb.
    trial = work / 'trial'
    (trial / 'bin').mkdir(parents=True)
    for name in ('lib', 'lib64'):
        if (root / name).is_dir():
            (trial / name).symlink_to(root / name, target_is_directory=True)
    exe = trial / 'bin/bash'
    shutil.copy2(shell, exe)
    debugger = trial / 'share/bashdb/bashdb-main.inc'
    debugger.parent.mkdir(parents=True)
    debugger.write_text("printf '%s\\n' debugger-from-copy\n")
    result = run(exe, ':', options=('--debugger',))
    check(result.stdout == 'debugger-from-copy\n', 'Bash did not load the local debugger file')
    if locale:
        catalog = trial / 'share/locale/fr/LC_MESSAGES/bash.mo'
        catalog.parent.mkdir(parents=True)
        po = ('msgid ""\nmsgstr "Content-Type: text/plain; charset=UTF-8\\n"\n\n'
              'msgid "command not found"\nmsgstr "translated-by-the-copy"\n')
        subprocess.run([root / 'bin/msgfmt', '-o', catalog, '-'], input=po.encode(), check=True)
        result = run(exe, 'ember_no_such_command_for_locale_test',
                     env={'LC_ALL': locale, 'LANGUAGE': 'fr'}, status=127)
        check('translated-by-the-copy' in result.stderr, 'Bash did not use the local message catalog')
    print(json.dumps(dict(default_path=entries, debugger=True, locale=locale, client=client)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prefix', required=True, type=Path)
    parser.add_argument('--forbid-prefix', action='append', type=Path, default=[])
    parser.add_argument('--locale', help='available UTF-8 locale for the NLS probe with SDK msgfmt')
    parser.add_argument('--client', action='store_true', help='also find and run the moved SDK client')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='bash-prefix-') as directory:
        probe(args.prefix.resolve(strict=True), Path(directory).resolve(), args.forbid_prefix,
              args.locale, args.client)


if __name__ == '__main__':
    main()
