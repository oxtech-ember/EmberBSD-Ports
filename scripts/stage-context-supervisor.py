#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Hold SDK locks over an owned pkgsrc stage process session."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import signal
import sys
import time


def drain_or_hold(group, ownership_error, *, delay=.25):
    """Never return while the SDK cannot prove the owned session drained."""
    reported = None
    while True:
        try:
            group.stop()
            return
        except ownership_error as exc:
            # Report each new reason once; the SDK names the remaining members.
            if str(exc) != reported:
                print(f'Cannot prove stage session drained ({exc}); retaining stage locks and retrying.',
                      file=sys.stderr, flush=True)
                reported = str(exc)
            time.sleep(delay)


def enter_contexts_when_available(stack, lock_sets, interrupted, sdk_error, lock_type, *, delay=.1):
    """Acquire a lock set atomically, retrying contention without a lock convoy."""
    reported = None
    while not interrupted:
        attempt = ExitStack()
        try:
            for paths, root in lock_sets:
                attempt.enter_context(lock_type(paths, root))
            stack.enter_context(attempt.pop_all())
            return True
        except BaseException as exc:
            attempt.close()
            if not isinstance(exc, sdk_error) or not isinstance(exc.__cause__, BlockingIOError):
                raise
            reason = str(exc)
            if reason != reported:
                print(f'{reason}; waiting for the current owner to finish.',
                      file=sys.stderr, flush=True)
                reported = reason
            time.sleep(delay)
    return False


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--entry', action='store_true', help=argparse.SUPPRESS)
    p.add_argument('--sdk-source', required=True, type=Path)
    p.add_argument('--locks', required=True, type=Path)
    p.add_argument('--bulk', action='store_true')
    p.add_argument('--host-jobs', type=int, help='join the SDK host CPU pool')
    p.add_argument('--packages', help='target package output root')
    p.add_argument('--native-packages', help='native package output root')
    p.add_argument('--manifest', type=Path)
    p.add_argument('--prefix-database', action='append', default=[],
                   help='package database whose prefix the stage reads')
    p.add_argument('command', nargs=argparse.REMAINDER)
    a = p.parse_args()
    if a.command[:1] == ['--']:
        a.command = a.command[1:]
    if not a.command or not os.path.isabs(a.command[0]):
        p.error('an absolute selected command is required')
    sys.path.insert(0, str(a.sdk_source / 'src'))
    if a.entry:
        if a.bulk:
            modes = ('build', 'selected-build', 'package', 'package-install', 'patch-refresh', 'buildlink-refresh')
            if len(a.command) != 5 or a.command[2] not in modes:
                p.error('invalid supervised cross-bulk entry')
            os.environ['CROSS_BULK_SUPERVISED'] = '|'.join([str(os.getppid()), *a.command[2:]])
        if a.prefix_database:
            from emberbsd_sdk import prefix_lock
            from emberbsd_sdk.errors import SDKError
            if any(not os.path.isabs(db) for db in a.prefix_database):
                p.error('give absolute package databases')
            # Register inside the owned session. Reader descriptors survive exec.
            try:
                prefix_lock.register(a.prefix_database)
            except SDKError as exc:
                print(f'prefix-lock: {exc}', file=sys.stderr)
                return 75
        os.execv(a.command[0], a.command)

    from emberbsd_sdk import paths, process
    from emberbsd_sdk.errors import ProcessOwnershipError, SDKError
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from cross_bulk_locks import lock_rows, MAX_BYTES

    handle, before = paths.open_regular(a.locks)
    with handle:
        spec = lock_rows(handle.read(MAX_BYTES + 1))
    paths.verify_stable(a.locks, before)
    # Use the same metadata as the workers. No extra bmake queries or
    # inherited lock descriptors are needed for a second STATE.
    declared_roots = {}
    stages = []
    package_roots = set()
    if a.bulk and (not a.packages or not a.native_packages):
        p.error('--bulk requires both package output roots')
    for raw, value, node in spec:
        if raw not in declared_roots:
            declared_roots[raw] = paths.canonical_new(raw)
        declared_root = declared_roots[raw]
        if a.bulk:
            native = node.endswith('@native')
            package_roots.add(a.native_packages if native else a.packages)
        work = paths.canonical_new(value)
        if not Path(work).is_relative_to(Path(declared_root)) or work == declared_root:
            raise ValueError('stage path is outside its lock root')
        stages.append((declared_root, value, work))

    outputs = set(declared_roots.values()) if a.bulk else set()
    outputs.update(paths.canonical_new(path) for path in package_roots)
    interrupted = []
    def on_signal(number, _frame):
        interrupted.append(number)
    for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(number, on_signal)
    with ExitStack() as stack:
        output_locks = []
        for root in sorted(outputs):
            if root == os.path.sep:
                raise ValueError('the filesystem root cannot be a build output')
            Path(root).mkdir(parents=True, exist_ok=True)
            paths.real_directory(root)
            output_locks.append(([root], root))
        if not enter_contexts_when_available(
                stack, output_locks, interrupted, SDKError, process.ContextLocks):
            return 128 + interrupted[0]
        # Only the output owner can create per-package directories.
        groups = {}
        work_roots = {}
        for declared_root, value, work in stages:
            parent = Path(work).parent
            parent.mkdir(parents=True, exist_ok=True)
            root = paths.canonical_existing(str(parent))
            paths.real_directory(root)
            work = paths.canonical_new(value)
            if os.path.lexists(value):
                paths.real_directory(value)
            if Path(work).parent != Path(root) or not Path(work).is_relative_to(Path(declared_root)):
                raise ValueError('stage path changed while resolving its lock root')
            previous_root = work_roots.setdefault(work, root)
            if previous_root != root:
                raise ValueError('same stage has different lock roots')
            groups.setdefault(root, set()).add(work)
        stage_locks = [(sorted(groups[root]), root) for root in sorted(groups)]
        if not enter_contexts_when_available(
                stack, stage_locks, interrupted, SDKError, process.ContextLocks):
            return 128 + interrupted[0]
        if interrupted:
            return 128 + interrupted[0]
        env = os.environ.copy()
        env.pop('CROSS_BULK_HOST_FIFO', None)
        if a.host_jobs is not None:
            if not a.bulk or not a.manifest:
                raise ValueError('--host-jobs requires a bulk build and manifest')
            from emberbsd_sdk import jobserver
            fifo = stack.enter_context(jobserver.worker_pool(
                a.manifest.with_suffix('.fifo'), a.host_jobs, env.get('MAKEFLAGS')))
            env['CROSS_BULK_HOST_FIFO'] = str(fifo)
            env['CROSS_BULK_CPUS'] = str(a.host_jobs)
        if a.bulk:
            if a.manifest is None:
                raise ValueError('supervised cross-bulk requires a stage manifest')
            values = [work for _, work, _ in spec]
            fd = os.open(a.manifest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
            with os.fdopen(fd, 'w') as manifest:
                manifest.write(''.join(value + '\n' for value in values))
                manifest.flush()
                os.fsync(manifest.fileno())
            env['CROSS_BULK_STAGE_MANIFEST'] = str(a.manifest)
        if a.bulk and len(a.command) == 5 and a.command[2] in ('patch-refresh', 'buildlink-refresh'):
            if len(spec) != 1:
                raise ValueError('stage refresh requires exactly one stage lock')
            env['CROSS_BULK_LOCKED_WORK'] = str(next(iter(next(iter(groups.values())))))
        command = a.command
        if a.bulk or a.prefix_database:
            command = [sys.executable, '-B', '-E', '-S', str(Path(__file__).resolve()), '--entry', *sys.argv[1:]]
        group = process.OwnedProcessGroup(command, cwd=os.getcwd(), env=env,
                                          stdin=None, stdout=None, stderr=None)
        group.start()
        try:
            while group.poll() is None and not interrupted:
                time.sleep(.05)
            result = group.poll()
            # A dead stage shell can leave bmake/compiler descendants writing.
            while not interrupted and group.inspector.members(group.pid):
                time.sleep(.05)
        finally:
            # An inspection failure must not silently release active stage locks.
            drain_or_hold(group, ProcessOwnershipError)
            if a.bulk:
                a.manifest.unlink()
        if interrupted:
            return 128 + interrupted[0]
        return 128 - result if result is not None and result < 0 else result if result is not None else 1


if __name__ == '__main__':
    raise SystemExit(main())
