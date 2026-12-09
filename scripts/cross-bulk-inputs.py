#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
r"""Print the recipe digest of one evaluated pkgsrc package.

The recipe digest is the part of a package's reuse key that comes from its
own recipe; reuse_key in scripts/cross-bulk.sh adds the provider interfaces
(scripts/cross_bulk_provider.py). The target ABI is among the evaluated
variables. It covers, after the selected pkgsrc root is replaced by a fixed
token:

* the evaluated values of the build-relevant variables that cross-bulk.sh
  queries with EMBERBSD_KEY_QUERY=yes (build_input_names: package name and
  path, distfiles, patches, options, languages and tools, configure, CMake
  and Meson arguments, make and install environment, targets and
  directories, compiler flags and programs, dependency patterns, the cross
  context, the native toolset selection and its C++ runtime ABI namespace; a
  target ABI field without a value is not part of the digest);
  PATH without directories in the work directory;
* the effective pkgsrc build options of each dependency;
* every file of the recipe directory, the distinfo file and every file
  under PATCHDIR, FILESDIR and LOCALPATCHES, byte for byte;
* the statements (every line except blank and comment-only lines) of every
  other makefile that the parse read: pkgsrc infrastructure, shared recipe
  fragments, buildlink3.mk files and MAKECONF;
* the toolchain: for CC, CXX, CPP, FC, NATIVE_CC, LD, AS, AR, NM, RANLIB,
  OBJCOPY and STRIP, the resolved program, its SHA256 and its --version
  answer.

Comments and blank lines of a shared makefile are not part of it, so a comment
in a shared makefile rebuilds nothing. Its assignments and conditionals are:
the evaluated variables above are not every variable that a build reads
(SUBST_SED.*, BUILDLINK_TRANSFORM, the hardening and wrapper settings, ...).
Files under the work directory (pkgsrc's generated makevars) and pkgsrc's
build-options.* cache files, whose values are the dependency build options
above, are skipped.

Usage: cross-bulk-inputs.py --pkgsrc DIR --wrkdir DIR --names 'NAME ...'
The values follow on standard input, one line per name, in the same order.
The names must include .CURDIR, .MAKE.MAKEFILES and PKGNAME. Any error
prints nothing and exits 1.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

SCHEMA = 'cross-bulk-inputs-v2'
TOKEN = '@PKGSRCDIR@'
TREES = ('PATCHDIR', 'FILESDIR')
MAKEFILE_NAME = re.compile(r'^(?:Makefile.*|.*\.mk)$')
# Compiler variables whose programs identify the toolchain.
TOOL_VARIABLES = ('CC', 'CXX', 'CPP', 'FC', 'NATIVE_CC', 'LD', 'AS', 'AR', 'NM', 'RANLIB',
                  'OBJCOPY', 'STRIP')
# The target ABI. A field without a value selects nothing and is not in the
# digest, so adding such a field keeps the keys of builds that do not use it.
TARGET_ABI_VARIABLES = ('MACHINE_ARCH', 'OPSYS', 'OS_VERSION', 'EMBERBSD_CROSS_TARGET',
                        'EMBERBSD_NATIVE_CXX_ABI_NAMESPACE')


class InputError(ValueError):
    """The inputs cannot be identified reliably."""


def logical_lines(text):
    """Split text into logical make lines; keep the raw text of each."""
    lines, buf = [], []
    for raw in text.split('\n'):
        buf.append(raw)
        if raw.endswith('\\'):
            continue
        lines.append('\n'.join(buf))
        buf = []
    if buf:
        lines.append('\n'.join(buf))
    return lines


def statements(text):
    """The statements of a makefile: its logical lines without blank and
    comment-only lines. A comment after a statement stays with it."""
    kept = []
    for line in logical_lines(text):
        body = line.strip()
        if body and not body.startswith('#'):
            kept.append(body)
    return kept


def inside(path, root):
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def replace_root(value, *roots):
    """Normalize real pkgsrc path components, including compiler search flags."""
    for root in sorted(set(roots), key=len, reverse=True):
        boundary = r"(^|(?<=[=:\s,'\"])|(?<=-I)|(?<=-L)|(?<=-B))"
        value = re.sub(boundary + re.escape(root) + r"(?=/|$|[\s:,'\"])", TOKEN, value)
    return value


def tool_identities(values, work, root):
    """The identity of each compiler that the build uses: its resolved path,
    the SHA256 of the program and its --version answer. A rebuilt or
    replaced toolchain at the same path gives another digest."""
    directories = [entry for entry in values.get('PATH', '').split(':')
                   if entry and not (work is not None and inside(Path(entry).resolve(), work))]
    # pkgsrc puts the cross tools context, not its bin directory, in PATH.
    if values.get('EMBERBSD_CROSS_TOOLS'):
        directories.append(os.path.join(values['EMBERBSD_CROSS_TOOLS'], 'bin'))
    tools = {}
    binary_digests = {}
    versions = {}
    for name in TOOL_VARIABLES:
        words = values.get(name, '').split()
        if not words:
            continue
        program = words[0]
        found = program if os.path.isabs(program) else shutil.which(program, path=os.pathsep.join(directories))
        if not found or not os.path.isfile(found):
            tools[name] = ['missing', program]
            continue
        real = os.path.realpath(found)
        before = os.stat(found)
        identity = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
        if identity not in binary_digests:
            digest = hashlib.sha256()
            with open(real, 'rb') as stream:
                for block in iter(lambda: stream.read(1 << 20), b''):
                    digest.update(block)
            binary_digests[identity] = digest.hexdigest()
        # A multicall compiler can report different versions when invoked
        # via another driver name. Only identical invocations share answers.
        invocation = (found, identity)
        if invocation not in versions:
            try:
                result = subprocess.run([found, '--version'], stdin=subprocess.DEVNULL, capture_output=True,
                                        timeout=60)
                versions[invocation] = result.stdout.decode('utf-8', 'replace')
            except (OSError, subprocess.SubprocessError):
                versions[invocation] = ''
        after = os.stat(found)
        if identity != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise InputError('compiler changed during input inspection: ' + found)
        tools[name] = [replace_root(real, root), binary_digests[identity],
                       replace_root(versions[invocation], root)]
    return tools


def digest_inputs(pkgsrc, wrkdir, values):
    for required in ('.CURDIR', '.MAKE.MAKEFILES', 'PKGNAME'):
        if required not in values:
            raise InputError('missing variable ' + required)
    given = os.path.abspath(pkgsrc)
    pkgsrc = Path(pkgsrc).resolve(strict=True)
    work = Path(wrkdir).resolve() if wrkdir else None
    curdir = Path(values['.CURDIR']).resolve(strict=True)
    if not inside(curdir, pkgsrc):
        raise InputError('recipe outside the selected pkgsrc root')
    own = {}

    def key_of(path):
        if inside(path, pkgsrc):
            return 'pkgsrc/' + path.relative_to(pkgsrc).as_posix()
        return 'external:' + hashlib.sha256(str(path).encode()).hexdigest()[:16]

    def add(path):
        path = Path(path)
        if not path.is_absolute():
            path = curdir / path
        if path.is_symlink() and path.is_dir():
            raise InputError('directory symlink in package inputs')
        resolved = path.resolve()
        if work is not None and inside(resolved, work):
            return
        own[key_of(resolved)] = resolved if resolved.is_file() else None

    for path in sorted(curdir.iterdir()):
        if path.is_file():
            add(path)
    if values.get('DISTINFO_FILE'):
        add(values['DISTINFO_FILE'])
    trees = [values.get(name, '') for name in TREES]
    local = values.get('LOCALPATCHES', '')
    if local and values.get('PKGPATH'):
        trees.append(str(Path(local) / values['PKGPATH']))
    for value in trees:
        if not value:
            continue
        tree = Path(value) if Path(value).is_absolute() else curdir / value
        if tree.is_dir():
            for path in sorted(tree.rglob('*')):
                if path.is_symlink() and path.is_dir():
                    raise InputError('directory symlink in package inputs')
                if path.is_file():
                    add(path)
    files = [[key, hashlib.sha256(path.read_bytes()).hexdigest() if path else 'missing']
             for key, path in sorted(own.items())]
    options = dict(entry.split('=', 1) for entry in values.get('_EMBER_PROVIDER_OPTIONS', '').split())
    makefile_list = values['.MAKE.MAKEFILES'].split()
    if not makefile_list:
        raise InputError('bmake did not report loaded makefiles')
    cache = values.get('PBULK_CACHE_DIRECTORY')
    cache = Path(cache).resolve() if cache else None
    shared = {}
    for value in makefile_list:
        path = Path(value) if Path(value).is_absolute() else curdir / value
        resolved = path.resolve()
        key = key_of(resolved)
        if key in own or (work is not None and inside(resolved, work)) or \
                (cache is not None and resolved.parent == cache and resolved.name.startswith('build-options.')):
            continue
        if not resolved.is_file():
            shared[key] = 'missing'
            continue
        content = resolved.read_bytes().decode('utf-8', 'surrogateescape')
        lines = statements(replace_root(content, str(pkgsrc), given))
        if lines:
            shared[key] = hashlib.sha256('\n'.join(lines).encode('utf-8', 'surrogateescape')).hexdigest()
    root = str(pkgsrc)
    variables = {}
    for name, value in values.items():
        if name in ('.MAKE.MAKEFILES', 'PBULK_CACHE_DIRECTORY', '_EMBER_PROVIDER_OPTIONS'):
            continue
        if name == 'PATH':
            value = ':'.join(entry for entry in value.split(':')
                             if not (work is not None and entry and inside(Path(entry).resolve(), work)))
        # The given root may name the resolved one through a symbolic link
        # (/var and /private/var on macOS). The work directory is a token too.
        value = replace_root(value, root, given)
        if work is not None:
            for spelling in sorted({str(work), os.path.abspath(wrkdir)}, key=len, reverse=True):
                value = value.replace(spelling, '@WRKDIR@')
        if name in TARGET_ABI_VARIABLES and not value:
            continue
        variables[name] = value
    document = {'schema': SCHEMA, 'files': files, 'commands': shared, 'variables': variables,
                'tools': tool_identities(values, work, root),
                'provider_build_options': {name: value for name, value in options.items() if value}}
    data = json.dumps(document, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(data).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n', 1)[0])
    parser.add_argument('--pkgsrc', required=True)
    parser.add_argument('--wrkdir', default='')
    parser.add_argument('--names', required=True)
    args = parser.parse_args(argv)
    names = args.names.split()
    lines = sys.stdin.read().split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    try:
        if len(names) != len(set(names)) or len(lines) != len(names):
            raise InputError('one value line per variable name is required')
        print(digest_inputs(args.pkgsrc, args.wrkdir, dict(zip(names, lines))))
    except (OSError, UnicodeError, InputError) as error:
        print('cross-bulk-inputs: ' + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
