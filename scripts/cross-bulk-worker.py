#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Run a pkgsrc build tool within its worker's CPU allocation."""

import argparse
from contextlib import ExitStack
import errno
import fcntl
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import tempfile


def allocation(state):
    state.seek(0)
    value = int(state.readline())
    if value < 1:
        raise ValueError('invalid worker CPU allocation')
    return value


def grant(budget, capacity):
    """Give additional slots to a worker and its active FIFO client."""
    with budget.open('r+') as state:
        fcntl.flock(state, fcntl.LOCK_EX)
        previous = allocation(state)
        if previous >= capacity:
            return
        # Record the budget first. A retry cannot issue these tokens twice.
        state.seek(0)
        state.write(str(capacity) + '\n')
        state.truncate()
        state.flush()
        try:
            writer = os.open(budget.with_suffix('.jobserver'), os.O_NONBLOCK | os.O_WRONLY)
        except OSError as error:
            if error.errno in (errno.ENOENT, errno.ENXIO):
                return  # The next invocation will read the new budget.
            raise
        try:
            if not stat.S_ISFIFO(os.fstat(writer).st_mode):
                raise ValueError('active worker jobserver is not a FIFO')
            tokens = b'+' * (capacity - previous)
            while tokens:
                tokens = tokens[os.write(writer, tokens):]
        except BrokenPipeError:
            pass  # The stage exited while the scheduler was granting its slots.
        finally:
            os.close(writer)


def share(directory, capacity):
    """Return the total reserved by workers after granting idle CPU slots."""
    allocations = {}
    for budget in sorted(directory.glob('*.jobs')):
        with budget.open() as state:
            allocations[budget] = allocation(state)
    reserved = sum(allocations.values())
    free = capacity - reserved
    if free <= 0:
        return reserved
    # A sole worker can use the slots later. With peers, grow live jobservers only.
    readers = [budget for budget in allocations
               if len(allocations) == 1 or budget.with_suffix('.jobserver').is_fifo()]
    if not readers:
        return reserved
    step, remainder = divmod(free, len(readers))
    for index, budget in enumerate(sorted(readers, key=allocations.get)):
        extra = step + (index < remainder)
        if extra:
            grant(budget, allocations[budget] + extra)
    return capacity


def bmake_jobs(value, limit):
    """Resolve BSD make's numeric or CPU-relative -j argument within the allocation."""
    if re.fullmatch(r'[+]?0[xX][0-9a-fA-F]+', value):
        number = int(value, 16)
    elif re.fullmatch(r'[+]?0[0-7]+', value):
        number = int(value, 8)
    elif re.fullmatch(r'[+]?[1-9][0-9]*', value):
        number = int(value)
    elif re.fullmatch(r'[+]?(?:[0-9]+(?:[.][0-9]*)?|[.][0-9]+)?C|[+]?(?:[0-9]+[.][0-9]*|[.][0-9]+)', value):
        factor = float(value.removesuffix('C') or 1)
        number = int(factor * (os.cpu_count() or 1))
    else:
        raise ValueError(f'invalid BSD make job count: {value}')
    if number < 1:
        raise ValueError(f'nonpositive BSD make job count: {value}')
    return min(number, limit)


def explicit_limit(command, limit, engine):
    # Keep an explicit package limit within its worker allocation.
    explicit = False
    # GNU Make accepts -krj8. Only flags without an argument may precede -j.
    short = r'(-[bBdehikLmnpqrRsStvw]*j)([0-9]*)' if engine == 'gmake' else r'(-j)([0-9]*)'
    for index, arg in enumerate(command[1:], start=1):
        if arg == '--':
            break
        if engine == 'bmake':
            match = re.fullmatch(r'(-[BNSWXeiknqrstw]*j)(.*)', arg)
            if match:
                flag, value = match.groups()
                if value:
                    command[index] = flag + str(bmake_jobs(value, limit))
                elif index + 1 < len(command):
                    command[index + 1] = str(bmake_jobs(command[index + 1], limit))
                else:
                    raise ValueError('missing BSD make job count')
                explicit = True
            continue
        match = re.fullmatch(short, arg)
        if match:
            option, number = match.groups()
        elif engine == 'gmake' and (arg == '--jobs' or re.fullmatch(r'--jobs=[0-9]+', arg)):
            option, _, number = arg.partition('=')
            option += '='
        else:
            continue
        if number:
            command[index] = option + str(min(int(number) or limit, limit))
        elif index + 1 < len(command) and command[index + 1].isdigit():
            value = int(command[index + 1])
            command[index + 1] = str(min(value or limit, limit))
        elif engine == 'gmake':
            command[index] = option + str(limit)
        else:
            continue
        explicit = True
    return explicit


def worker_makeflags(inherited, fifo):
    # bmake quotes whitespace in command-line assignments. Preserve those words
    # and GNU make's -- variable section, replacing only the parent's job options.
    words = iter(re.findall(r'(?:\\.|[^\s\\])+', inherited or ''))
    kept = []
    word = next(words, None)
    while word is not None and word != '--':
        if word in ('-j', '--jobs', '-J'):
            option, word = word, next(words, None)
            argument = r'\d+,\d+' if option == '-J' else r'\d+'
            if word is not None and re.fullmatch(argument, word):
                word = next(words, None)
            continue
        if not re.fullmatch(r'-j\d+|-J\d+,\d+|--jobs=\d+|--jobserver-(?:auth|fds|style)=.*', word):
            kept.append(word)
        word = next(words, None)
    job_options = ['-j', f'--jobserver-auth=fifo:{fifo}'] if fifo is not None else []
    # Ninja treats 'n' in the first bare word as GNU make's dry-run flag.
    # bmake may put a package variable assignment in that position.
    if kept and not kept[0].startswith('-') and '=' in kept[0]:
        kept = job_options + kept
    else:
        kept.extend(job_options)
    if word == '--':
        kept.extend((word, *words))
    return ' '.join(kept)


def run_child(command, env, descriptors=()):
    child = None
    received = []

    def stop(signum, _frame):
        if child is None:
            received.append(signum)
        else:
            child.send_signal(signum)

    previous = {sig: signal.signal(sig, stop) for sig in (signal.SIGINT, signal.SIGHUP, signal.SIGTERM)}
    try:
        child = subprocess.Popen(command, env=env, pass_fds=descriptors)
        for signum in received:
            child.send_signal(signum)
        result = child.wait()
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    return result if result >= 0 else 128 - result


def supports_fifo(engine, program):
    if engine == 'bmake':
        return True  # The selected SDK bmake accepts jobserver descriptors with -J.
    if engine == 'gmake':
        version = subprocess.run([program, '--version'], capture_output=True, check=True,
                                 text=True, env=dict(os.environ, LC_ALL='C'), timeout=60).stdout
        match = re.match(r'GNU Make (\d+)\.(\d+)', version)
        return bool(match and tuple(map(int, match.groups())) >= (4, 4))
    from emberbsd_sdk import profile_build
    return (hasattr(profile_build, 'NINJA_MINIMUM') and
            profile_build.ninja_version(program) >= profile_build.NINJA_MINIMUM)


def run(budget, fixed, command, sdk_source, safe, capped, engine):
    env = dict(os.environ)
    if engine == 'bmake':
        # The surrounding pkgsrc make can export descriptors closed at exec.
        for name in ('MAKEFLAGS', 'MFLAGS'):
            if name in env:
                env[name] = worker_makeflags(env[name], None)
    if env.get('EMBERBSD_BULK_WORKER_ACTIVE') == str(budget):
        # A build command can call pkgsrc recursively. It already occupies one
        # outer slot and must not wait on its own worker lock.
        if not explicit_limit(command, 1, engine):
            command[1:1] = ['-j', '1']
        os.execvpe(command[0], command, env)
    # All invocations in this worker share its single implicit slot,
    # including fixed/serial and custom multidir recipes.
    with budget.with_suffix('.worker-lock').open('a') as client, ExitStack() as server:
        fcntl.flock(client, fcntl.LOCK_EX)
        descriptors = ()
        env['EMBERBSD_BULK_WORKER_ACTIVE'] = str(budget)
        with budget.open() as state:
            fcntl.flock(state, fcntl.LOCK_EX)
            available = allocation(state)
            limit = 1 if safe == 'no' else min(available, fixed)
            if not explicit_limit(command, limit, engine):
                sys.path.insert(0, str(sdk_source / 'src'))
                # Both clients delimit the authentication word with whitespace.
                directory = str(budget.parent)
                if re.search(r'\s', directory):
                    directory = tempfile.gettempdir()
                adaptive = safe != 'no' and capped != 'yes' and not re.search(r'\s', directory)
                if adaptive and supports_fifo(engine, command[0]):
                    from emberbsd_sdk import jobserver
                    root = Path(server.enter_context(tempfile.TemporaryDirectory(dir=directory, prefix='.jobserver-')))
                    fifo = root / 'jobs'
                    server.enter_context(jobserver.serve(fifo, available))
                    active = budget.with_suffix('.jobserver')
                    active.unlink(missing_ok=True)
                    active.symlink_to(fifo)
                    server.callback(active.unlink, missing_ok=True)
                    if engine == 'bmake':
                        reader = os.open(fifo, os.O_RDONLY | os.O_NONBLOCK)
                        server.callback(os.close, reader)
                        writer = os.open(fifo, os.O_WRONLY | os.O_NONBLOCK)
                        server.callback(os.close, writer)
                        descriptors = (reader, writer)
                        # -j is a local ceiling. The FIFO controls live concurrency.
                        capacity = int(env.get('EMBERBSD_BULK_WORKER_CAPACITY', available))
                        command[1:1] = ['-j', str(max(available, capacity)), '-J', f'{reader},{writer}']
                    else:
                        env['MAKEFLAGS'] = worker_makeflags(env.get('MAKEFLAGS'), fifo)
                        if 'MFLAGS' in env:
                            env['MFLAGS'] = worker_makeflags(env['MFLAGS'], fifo)
                else:
                    command[1:1] = ['-j', str(limit)]
        return run_child(command, env, descriptors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest='action', required=True)
    for name in ('grant', 'share', 'run'):
        action = subparsers.add_parser(name)
        action.add_argument('budget', type=Path)
        action.add_argument('jobs', type=int)
        if name == 'run':
            action.add_argument('safe')
            action.add_argument('capped', choices=('yes', 'no'))
            action.add_argument('sdk_source', type=Path)
            action.add_argument('engine', choices=('ninja', 'gmake', 'bmake'))
            action.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.jobs < 1 or not args.budget.is_absolute():
        parser.error('select a positive allocation and an absolute worker budget path')
    try:
        if args.action == 'share':
            print(share(args.budget, args.jobs))
            return 0
        if args.action == 'grant':
            grant(args.budget, args.jobs)
            return 0
        if not args.command:
            parser.error('select the build command')
        return run(args.budget, args.jobs, args.command, args.sdk_source, args.safe, args.capped, args.engine)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f'cross-bulk-worker: {error}\n')


if __name__ == '__main__':
    sys.exit(main())
