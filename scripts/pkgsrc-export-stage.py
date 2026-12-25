#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Keep one pkgsrc export per fingerprint of its inputs.

The fingerprint covers the Git object IDs of the pinned upstream/pkgsrc
gitlink and the committed objects of every overlay input that
scripts/prepare-pkgsrc.py reads (pkgsrc/export.conf with its recipes,
patches, files and manifests, and the exporter itself), their checkout
permissions and the patch tool.
The Ports commit is not part of it, so a Ports change outside those inputs
reuses the stage. Inputs must be committed: an uncommitted change has no Git
object id, and the stage is refused instead of being keyed wrongly; so is an
untracked or ignored file inside an input. Local metadata excluded by the
exporter does not change the fingerprint.

  pkgsrc-export-stage.py fingerprint --sdk-source SDK --git GIT --patch PATCH
  pkgsrc-export-stage.py prepare ROOT --sdk-source SDK --git GIT --patch PATCH
  pkgsrc-export-stage.py retire CURRENT PREVIOUS
  pkgsrc-export-stage.py prune ROOT --sdk-source SDK --git GIT --patch PATCH [--dry-run]
  pkgsrc-export-stage.py hold-fd FD

prepare prints the stage directory ROOT/FINGERPRINT. It creates the stage in
a private directory and renames it into place, or verifies an existing one.
Consumers read DIRECTORY/pkgsrc and never write into it. Several runs that
prepare the same fingerprint at once take ROOT/.lock-FINGERPRINT in turn:
one exports, the others wait and reuse its stage instead of exporting the
same tree again. Use one ROOT for all tasks on a host so that every task of
one Ports state reads the same export.

A reader holds the shared lock ROOT/.lock-FINGERPRINT while it uses a stage:
pkgsrc-source-identity.shared_export takes it for Python readers, and
hold-fd takes it on a descriptor that a shell opened on that file (as
cross-bulk.sh does for PKGSRCDIR), so the lock lasts as long as the shell.
retire removes only the specified previous stage next to the current one.
Pass absolute stage paths after switching all configurations that use PREVIOUS.
It keeps a busy stage and accepts an already removed stage on retry.
prune removes every stage except the current fingerprint, and partial exports
of ended processes, but only a stage whose lock it can take exclusively at
once; a stage in use stays. It prints the removed and busy stages and the
bytes freed. With --dry-run, it reports current, eligible, and active stages
with allocated-size estimates without creating lock files or removing data.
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
import stat
import subprocess
import sys

FINGERPRINT = re.compile(r'[0-9a-f]{64}')

PORTS = Path(__file__).resolve().parents[1]
FORMAT = 'emberbsd-pkgsrc-export-stage'
VERSION = 2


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
    # Test only actual ancestors. Comparing every recipe with every other
    # input made discovery quadratic in the number of overlay entries.
    def covered(path):
        parent = path.rpartition('/')[0]
        while parent:
            if parent in result:
                return True
            parent = parent.rpartition('/')[0]
        return False

    return sorted(path for path in result if not covered(path))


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


def _require_clean(git, root, paths):
    # Ignored recipe inputs count too. Only the exporter's excluded local
    # metadata may be untracked without changing the resulting payload.
    changed = _git(git, root, 'status', '--porcelain=v1', '-z', '--untracked-files=all',
                   '--ignored=matching', '--', *paths)
    if not changed:
        return
    exporter = _exporter(root)
    entries = [entry for entry in changed.decode('utf-8', 'surrogateescape').split('\0')
               if entry and not (entry[:2] in ('??', '!!') and exporter.export_metadata(entry[3:]))]
    if entries:
        names = sorted({entry[3:] for entry in entries if len(entry) > 3})
        raise ValueError('uncommitted pkgsrc export inputs have no Git fingerprint: ' + ', '.join(names[:5]))


def _checkout_modes(git, root, paths):
    """Include permissions that Git tree IDs omit and the exporter preserves."""
    # Use tracked names so that excluded cache files and their parent
    # directories cannot select a new stage.
    tracked = _git(git, root, '--literal-pathspecs', 'ls-files', '-z', '--', *paths)
    exporter = _exporter(root)
    roots = set(paths)
    modes = {}
    for raw in tracked.split(b'\0'):
        name = os.fsdecode(raw)
        while name and name not in modes:
            path = root / name
            mode = path.lstat().st_mode
            modes[name] = stat.S_IMODE(mode)
            if stat.S_ISLNK(mode):
                # The receipt records the link. The exporter copies the target.
                target = exporter.resolve_source(root, path, 'export input', relative_links=True)
                modes[name] = (modes[name], stat.S_IMODE(target.stat().st_mode))
            if name in roots:
                break
            name = name.rpartition('/')[0]
    return fingerprint(modes)


def fingerprint_inputs(git, patch, root=PORTS, *, check_clean=True):
    root = Path(root).resolve(strict=True)
    git, patch = _executable(git, 'git'), _executable(patch, 'patch')
    paths = input_paths(root)
    if check_clean:
        _require_clean(git, root, paths)
    pin = _git(git, root, '-c', 'core.fsmonitor=false', 'ls-files', '--stage', '--', 'upstream/pkgsrc').split()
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
            'objects': objects, 'checkout_modes_sha256': _checkout_modes(git, root, paths),
            'patch': {'path': patch, 'sha256': patch_sha256}}


def fingerprint(inputs):
    encoded = json.dumps(inputs, sort_keys=True, separators=(',', ':')).encode('ascii')
    return hashlib.sha256(encoded).hexdigest()


def _selector(root):
    spec = importlib.util.spec_from_file_location('pkgsrc_source_identity', Path(root) / 'scripts/pkgsrc-source-identity.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify(directory, git, patch, sdk_source, root=PORTS, *, revision=None):
    """Verify a keyed stage and optionally bind its inputs to the selected HEAD."""
    def check_head():
        if revision is not None and _git(git, root, 'rev-parse', 'HEAD').decode().strip() != revision:
            raise ValueError('selected export revision differs from Ports HEAD')

    directory = Path(directory)
    _executable(git, 'git')
    check_head()
    inputs = fingerprint_inputs(git, patch, root)
    if directory.name != fingerprint(inputs):
        raise ValueError('pkgsrc export stage was made from different inputs')
    tree = _selector(root).verify_shared_export(directory, root, git, sdk_source, patch)
    check_head()
    return tree


def prepare(root_directory, git, patch, sdk_source, root=PORTS):
    """Create or reuse ROOT/FINGERPRINT with the canonical receipt."""
    stages = Path(root_directory)
    if not stages.is_absolute():
        raise ValueError('pkgsrc export stage root must be absolute')
    stages.mkdir(parents=True, exist_ok=True)
    root = Path(root).resolve(strict=True)
    git, patch = _executable(git, 'git'), _executable(patch, 'patch')
    head = _git(git, root, 'rev-parse', 'HEAD')
    inputs = fingerprint_inputs(git, patch, root, check_clean=False)
    key = fingerprint(inputs)
    final = stages / key
    selector = _selector(root)
    open_lock = selector.open_stage_lock

    def check_selection():
        # Check the worktree once, after any wait for a concurrent producer.
        # A new HEAD can change the set of paths in export.conf itself.
        _require_clean(git, root, inputs['objects'])
        if _git(git, root, 'rev-parse', 'HEAD') != head:
            raise ValueError('Ports HEAD changed during export selection')

    def reuse():
        check_selection()
        if _checkout_modes(git, root, inputs['objects']) != inputs['checkout_modes_sha256']:
            raise ValueError('pkgsrc input permissions changed during export selection')
        selector.verify_shared_export(final, root, git, sdk_source, patch)
        return final, True

    if os.path.lexists(final):
        lock = open_lock(final, fcntl.LOCK_SH)
        try:
            if os.path.lexists(final):
                return reuse()
        finally:
            os.close(lock)
    # One exporter per fingerprint: a concurrent run waits here and then
    # finds the stage. The lock file stays; it holds no data.
    lock = open_lock(final, fcntl.LOCK_EX, os.O_RDWR, 0o600)
    try:
        if os.path.lexists(final):
            return reuse()
        check_selection()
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
    _selector(root).verify_shared_export(final, root, git, sdk_source, patch)
    return final, False


def _size(path):
    total = 0
    for directory, _, files in os.walk(path):
        for name in files:
            try:
                total += os.lstat(os.path.join(directory, name)).st_blocks * 512
            except OSError:
                pass
    return total


def _retirement_size(path, selector):
    """Check for local changes during the size pass, under the exclusive lock."""
    for entry in path.parent.iterdir():
        if entry.name.startswith(f'.prune-{path.name}-') and entry.name.rsplit('-', 1)[1].isdigit():
            raise ValueError(f'inspect interrupted removal before retrying: {entry}')
    try:
        original = path.lstat()
    except FileNotFoundError:
        return None
    if original.st_dev != path.parent.stat().st_dev:
        raise ValueError(f'cannot retire a mounted stage: {path}')
    selector.read_shared_export(path)
    if set(os.listdir(path)) != {selector.SHARED_EXPORT_RECEIPT, 'pkgsrc'}:
        raise ValueError(f'unexpected files in the previous stage: {path}')
    receipt = (path / selector.SHARED_EXPORT_RECEIPT).stat()
    total = receipt.st_blocks * 512
    pending = [path / 'pkgsrc']
    while pending:
        item = pending.pop()
        info = os.lstat(item)
        if info.st_dev != original.st_dev or max(info.st_mtime_ns, info.st_ctime_ns) > receipt.st_mtime_ns:
            raise ValueError(f'pkgsrc tree changed after export: {item}')
        if stat.S_ISDIR(info.st_mode):
            with os.scandir(item) as entries:
                pending.extend(entry.path for entry in entries)
        else:
            total += info.st_blocks * 512
    if not os.path.samestat(original, path.lstat()):
        raise ValueError(f'previous stage changed during retirement: {path}')
    return total


def _remove_unheld(stages, key, path, open_lock, *, retiring=None):
    """Return (removed, size) under an exclusive stage lock, or None if busy."""
    lock_path = stages / f'.lock-{key}'
    try:
        lock = open_lock(stages / key, fcntl.LOCK_EX | fcntl.LOCK_NB, os.O_RDWR)
    except BlockingIOError:
        return None
    try:
        if retiring is not None:
            size = _retirement_size(path, retiring)
        else:
            size = _size(path) if os.path.lexists(path) else None
        if size is not None:
            # Rename first, so no reader can open a half-removed tree.
            doomed = stages / f'.prune-{key}-{os.getpid()}'
            os.rename(path, doomed)
            shutil.rmtree(doomed)
        if not os.path.lexists(stages / key):
            (stages / f'.verified-{key}').unlink(missing_ok=True)
            os.unlink(lock_path)
        return size is not None, size or 0
    finally:
        os.close(lock)


def retire(current, previous, root=PORTS):
    """Retire a single replaced export without scanning other profiles."""
    current, previous = Path(current), Path(previous)
    for path in (current, previous):
        if not path.is_absolute() or not FINGERPRINT.fullmatch(path.name):
            raise ValueError(f'expected an absolute fingerprinted stage: {path}')
    if current.name == previous.name or not current.parent.samefile(previous.parent):
        raise ValueError('the previous stage must be a different sibling of the current stage')
    selector = _selector(root)

    lock = selector.open_stage_lock(current, fcntl.LOCK_SH | fcntl.LOCK_NB)
    try:
        selector.read_shared_export(current)
        result = _remove_unheld(current.parent, previous.name, current.parent / previous.name,
                                selector.open_stage_lock, retiring=selector)
    finally:
        os.close(lock)
    removed, size = result or (False, 0)
    return {'current': current.name, 'removed': [previous.name] if removed else [],
            'busy': [previous.name] if result is None else [], 'freed_bytes': size}


def _alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def prune(root_directory, git, patch, root=PORTS, *, dry_run=False):
    """Keep only the current stage; skip any stage that a reader holds."""
    stages = Path(root_directory)
    if not stages.is_absolute() or not stages.is_dir():
        raise ValueError('pkgsrc export stage root must be an absolute directory')
    current = fingerprint(fingerprint_inputs(git, patch, root))
    current_path = stages / current
    eligible, active = [], []
    open_lock = None if dry_run else _selector(root).open_stage_lock
    removed, busy, freed = [], [], 0
    for entry in sorted(stages.iterdir()):
        name = entry.name
        if FINGERPRINT.fullmatch(name):
            if name == current:
                continue
            key, path, reason = name, entry, 'non-current fingerprinted stage'
        elif name.startswith('.partial-') or name.startswith('.prune-'):
            key, _, pid = name.split('-', 1)[1].rpartition('-')
            if not FINGERPRINT.fullmatch(key) or not pid.isdigit():
                continue
            if _alive(int(pid)):
                if dry_run:
                    active.append(dict(stage=name, reason=f'producer process {pid} is alive'))
                continue
            path, reason = entry, 'partial stage from an ended process'
        elif name.startswith('.lock-') and FINGERPRINT.fullmatch(name[6:]):
            key, path = name[6:], stages / name[6:]
            if key == current or os.path.lexists(path):
                continue
            reason = 'orphan lock file'
        else:
            continue
        if not dry_run:
            result = _remove_unheld(stages, key, path, open_lock)
            if result is None:
                busy.append(name)
            else:
                removed.append(name)
                freed += result[1]
            continue
        lock_path = stages / f'.lock-{key}'
        try:
            descriptor = os.open(lock_path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            descriptor = None
            size = _size(path) if path.is_dir() and not path.is_symlink() else 0
        if descriptor is not None:
            try:
                if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                    active.append(dict(stage=name, reason='lock path is not a regular file'))
                    continue
                try:
                    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    active.append(dict(stage=name, reason='a reader or writer holds the stage lock'))
                    continue
                size = _size(path) if path.is_dir() and not path.is_symlink() else 0
            finally:
                os.close(descriptor)
        eligible.append(dict(stage=name, reason=reason, estimated_bytes=size))
    if dry_run:
        current_size = _size(current_path) if current_path.is_dir() and not current_path.is_symlink() else 0
        return dict(dry_run=True, current=dict(stage=current, estimated_bytes=current_size),
                    eligible=eligible, active=active,
                    estimated_freed_bytes=sum(item['estimated_bytes'] for item in eligible))
    return {'current': current, 'removed': removed, 'busy': busy, 'freed_bytes': freed}


def hold_fd(descriptor):
    """Take the shared stage lock on a descriptor that the caller keeps open."""
    fcntl.flock(descriptor, fcntl.LOCK_SH)
    if not os.fstat(descriptor).st_nlink:
        raise ValueError('pkgsrc export stage lock was removed before the reader acquired it')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    hold = commands.add_parser('hold-fd')
    hold.add_argument('descriptor', type=int, help='open descriptor of ROOT/.lock-FINGERPRINT')
    retire_command = commands.add_parser('retire')
    retire_command.add_argument('current', help='absolute stage used by the successful build')
    retire_command.add_argument('previous', help='absolute sibling stage to retire')
    for name in ('fingerprint', 'prepare', 'prune'):
        command = commands.add_parser(name)
        if name == 'prune':
            command.add_argument('--dry-run', action='store_true',
                                 help='report removable and active stages without changing ROOT')
        if name in ('prepare', 'prune'):
            command.add_argument('root', help='absolute directory holding the stages')
        command.add_argument('--sdk-source', required=True, help='absolute SDK source')
        command.add_argument('--git', required=True, help='absolute Git executable')
        command.add_argument('--patch', required=True, help='absolute patch tool')
    args = parser.parse_args(argv)
    try:
        if args.command == 'hold-fd':
            hold_fd(args.descriptor)
            return 0
        if args.command == 'retire':
            result = retire(args.current, args.previous)
        elif not Path(args.sdk_source).is_absolute() or not Path(args.sdk_source).is_dir():
            raise ValueError('SDK source must be an absolute existing directory')
        elif args.command == 'fingerprint':
            inputs = fingerprint_inputs(args.git, args.patch)
            result = {'fingerprint': fingerprint(inputs), 'inputs': inputs}
        elif args.command == 'prune':
            result = prune(args.root, args.git, args.patch, dry_run=args.dry_run)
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
