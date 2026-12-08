#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Keep one pkgsrc export per Git fingerprint of its inputs.

The fingerprint is a hash of Git object ids: the pinned upstream/pkgsrc
gitlink and the committed objects of every overlay input that
scripts/prepare-pkgsrc.py reads (pkgsrc/export.conf with its recipes,
patches, files and manifests, and the exporter itself), plus the patch tool.
The Ports commit is not part of it, so a Ports change outside those inputs
reuses the stage. Inputs must be committed: an uncommitted change has no Git
object id, and the stage is refused instead of being keyed wrongly; so is an
untracked or ignored file inside an input. Local metadata excluded by the
exporter does not change the fingerprint.

  pkgsrc-export-stage.py fingerprint --sdk-source SDK --git GIT --patch PATCH
  pkgsrc-export-stage.py prepare ROOT --sdk-source SDK --git GIT --patch PATCH

prepare prints the stage directory ROOT/FINGERPRINT. It creates the stage in
a private directory and renames it into place, or verifies an existing one.
Consumers read DIRECTORY/pkgsrc and never write into it. Several runs that
prepare the same fingerprint at once take ROOT/.lock-FINGERPRINT in turn:
one exports, the others wait and reuse its stage instead of exporting the
same tree again. Use one ROOT for all tasks on a host so that every task of
one Ports state reads the same export.
"""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

PORTS = Path(__file__).resolve().parents[1]
FORMAT = 'emberbsd-pkgsrc-export-stage'
VERSION = 1


def _executable(path, role):
    if not path or not os.path.isabs(path) or not os.path.isfile(path) or not os.access(path, os.X_OK):
        raise ValueError(f'{role} must be an absolute executable')
    return path


def _environment(*tools):
    """Run only the selected tools, with no inherited search path."""
    env = {name: os.environ[name] for name in ('HOME', 'TMPDIR') if name in os.environ}
    env.update(LC_ALL='C', GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1',
               GIT_CONFIG_NOSYSTEM='1', PATCH_VERSION_CONTROL='none',
               PATH=os.pathsep.join(dict.fromkeys(os.path.dirname(tool) for tool in tools)))
    return env


def _git(git, root, *args):
    return subprocess.run([git, '-C', str(root), *args], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, env=_environment(git)).stdout


def _exporter(root):
    spec = importlib.util.spec_from_file_location('emberbsd_pkgsrc_export', root / 'scripts/prepare-pkgsrc.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def input_paths(root):
    """Return the Ports-relative paths that the exporter reads."""
    exporter = _exporter(root)
    sources = {root / 'scripts/prepare-pkgsrc.py', root / 'pkgsrc'}
    sources.update(exporter.configuration_input_paths(root))
    result = set()
    for source in sources:
        relative = Path(os.path.normpath(source)).relative_to(root).as_posix()
        if relative.startswith('upstream/'):
            raise ValueError(f'export input inside the upstream checkout: {relative}')
        result.add(relative)
    # A path inside another listed directory is covered by that tree's id.
    return sorted(path for path in result
                  if not any(path.startswith(other + '/') for other in result))


def _object_ids(git, root, paths):
    """Resolve HEAD tree/blob ids in one Git process, preserving path order."""
    if len(set(paths)) != len(paths) or any(any(char in path for char in '\r\n\0') for path in paths):
        raise ValueError('invalid pkgsrc export input path list')
    if not paths:
        return {}
    request = b''.join(b'HEAD:' + os.fsencode(path) + b'\n' for path in paths)
    result = subprocess.run([git, '-C', str(root), 'cat-file', '--batch-check'],
                            input=request, check=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, env=_environment(git))
    rows = result.stdout.splitlines()
    if len(rows) != len(paths):
        raise ValueError('Git returned an incomplete pkgsrc export input list')
    objects = {}
    for path, row in zip(paths, rows):
        fields = row.split()
        if (len(fields) != 3 or
                re.fullmatch(rb'(?:[0-9a-f]{40}|[0-9a-f]{64})', fields[0]) is None or
                fields[1] not in (b'blob', b'tree', b'commit', b'tag') or
                not fields[2].isdigit()):
            raise ValueError('pkgsrc export input is missing from HEAD: ' + path)
        objects[path] = fields[0].decode('ascii')
    return objects


def fingerprint_inputs(git, patch, root=PORTS):
    root = Path(root).resolve(strict=True)
    git, patch = _executable(git, 'git'), _executable(patch, 'patch')
    paths = input_paths(root)
    # Ignored recipe inputs count too. Only the exporter's excluded local
    # metadata may be untracked without changing the resulting payload.
    changed = _git(git, root, 'status', '--porcelain=v1', '-z', '--untracked-files=all',
                   '--ignored=matching', '--', *paths)
    exporter = _exporter(root)
    entries = [entry for entry in changed.decode('utf-8', 'surrogateescape').split('\0')
               if entry and not (entry[:2] in ('??', '!!') and exporter.export_metadata(entry[3:]))]
    if entries:
        names = sorted({entry[3:] for entry in entries if len(entry) > 3})
        raise ValueError('uncommitted pkgsrc export inputs have no Git fingerprint: ' + ', '.join(names[:5]))
    pin = _git(git, root, 'ls-files', '--stage', '--', 'upstream/pkgsrc').split()
    if len(pin) != 4 or pin[0] != b'160000' or pin[2] != b'0':
        raise ValueError('expected one pinned pkgsrc gitlink')
    objects = _object_ids(git, root, paths)
    with open(patch, 'rb') as stream:
        patch_sha256 = hashlib.sha256(stream.read()).hexdigest()
    identity = _selector(root)
    return {'format': FORMAT, 'version': VERSION,
            'receipt': {'format': identity.SHARED_EXPORT_FORMAT,
                        'version': identity.SHARED_EXPORT_VERSION},
            'upstream': pin[1].decode('ascii'),
            'objects': objects, 'patch': {'path': patch, 'sha256': patch_sha256}}


def fingerprint(inputs):
    encoded = json.dumps(inputs, sort_keys=True, separators=(',', ':')).encode('ascii')
    return hashlib.sha256(encoded).hexdigest()


def _selector(root):
    spec = importlib.util.spec_from_file_location('pkgsrc_source_identity', Path(root) / 'scripts/pkgsrc-source-identity.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify(directory, git, patch, sdk_source, root=PORTS):
    """Verify a keyed stage using the canonical shared export receipt."""
    directory = Path(directory)
    inputs = fingerprint_inputs(git, patch, root)
    if directory.name != fingerprint(inputs):
        raise ValueError('pkgsrc export stage was made from different inputs')
    return _selector(root).shared_export(directory, root, git, sdk_source, patch)


def prepare(root_directory, git, patch, sdk_source, root=PORTS):
    """Create or reuse ROOT/FINGERPRINT with the canonical receipt."""
    stages = Path(root_directory)
    if not stages.is_absolute():
        raise ValueError('pkgsrc export stage root must be absolute')
    stages.mkdir(parents=True, exist_ok=True)
    inputs = fingerprint_inputs(git, patch, root)
    key = fingerprint(inputs)
    final = stages / key
    if os.path.lexists(final):
        verify(final, git, patch, sdk_source, root)
        return final, True
    # One exporter per fingerprint: a concurrent run waits here and then
    # finds the stage. The lock file stays; it holds no data.
    lock = os.open(stages / f'.lock-{key}', os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if os.path.lexists(final):
            verify(final, git, patch, sdk_source, root)
            return final, True
        return _create(stages, final, key, inputs, git, patch, sdk_source, root)
    finally:
        os.close(lock)


def _create(stages, final, key, inputs, git, patch, sdk_source, root):
    partial = stages / f'.partial-{key}-{os.getpid()}'
    try:
        _selector(root).create_shared_export(partial, root, git, sdk_source, patch)
        if fingerprint_inputs(git, patch, root) != inputs:
            raise ValueError('pkgsrc export inputs changed during the export')
        try:
            os.rename(partial, final)
        except OSError:
            if not os.path.lexists(final):
                raise
            verify(final, git, patch, sdk_source, root)
            return final, True
    finally:
        if os.path.lexists(partial):
            shutil.rmtree(partial)
    verify(final, git, patch, sdk_source, root)
    return final, False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('fingerprint', 'prepare'):
        command = commands.add_parser(name)
        if name == 'prepare':
            command.add_argument('root', help='absolute directory holding the stages')
        command.add_argument('--sdk-source', required=True, help='absolute SDK source')
        command.add_argument('--git', required=True, help='absolute Git executable')
        command.add_argument('--patch', required=True, help='absolute patch tool')
    args = parser.parse_args(argv)
    try:
        if not Path(args.sdk_source).is_absolute() or not Path(args.sdk_source).is_dir():
            raise ValueError('SDK source must be an absolute existing directory')
        if args.command == 'fingerprint':
            inputs = fingerprint_inputs(args.git, args.patch)
            result = {'fingerprint': fingerprint(inputs), 'inputs': inputs}
        else:
            directory, reused = prepare(args.root, args.git, args.patch, args.sdk_source)
            result = {'directory': str(directory), 'fingerprint': directory.name, 'reused': reused}
        sys.stdout.write(json.dumps(result, sort_keys=True) + '\n')
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        detail = getattr(error, 'stderr', None)
        if detail:
            error = f'{error}: {detail.decode("utf-8", "replace").strip()}'
        print('pkgsrc export stage: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
