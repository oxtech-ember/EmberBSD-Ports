#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Check the tokens that cross-bulk-worker.py takes from the shared jobserver.

A fixture build tool records its arguments and MAKEFLAGS and waits. The test
counts the free tokens in the FIFO while it runs and after it ends: a shared
GNU make holds one token, an explicit -j2 holds two, a limited recipe holds
its limit, a nested call holds none, and SIGTERM gives every token back.
Usage: cross-bulk-worker-tokens.py NEW_WORK_DIRECTORY
"""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

RUNNER = Path(__file__).resolve().parents[1] / 'cross-bulk-worker.py'
TOOL = '''import json, os, pathlib, sys, time
state = pathlib.Path(os.environ['TOOL_STATE'])
(state / 'argv').write_text(json.dumps([sys.argv[1:], os.environ.get('MAKEFLAGS', '')]))
while not (state / 'release').exists():
    time.sleep(0.02)
'''
CAPACITY = 6


def free(server):
    """Count the free tokens and put them back."""
    try:
        taken = os.read(server, 64)
    except BlockingIOError:
        taken = b''
    os.write(server, taken)
    return len(taken)


def case(work, server, fifo, name, *, jobs=CAPACITY, safe='yes', capped='no', args=(), env=None, stop=False, total=CAPACITY):
    state = work / name
    state.mkdir()
    command = [sys.executable, '-B', str(RUNNER), 'run', str(fifo), str(jobs), safe, capped, str(work),
               'gmake', str(work / 'tool'), *args]
    environment = dict(os.environ, EMBERBSD_BULK_WORKER_CAPACITY=str(CAPACITY), TOOL_STATE=str(state),
                       **(env or {}))
    environment.pop('MAKEFLAGS', None)
    child = subprocess.Popen(command, env=environment)
    deadline = time.monotonic() + 15
    while not (state / 'argv').exists():
        assert child.poll() is None and time.monotonic() < deadline, name
        time.sleep(0.02)
    held = total - free(server)
    if stop:
        child.send_signal(signal.SIGTERM)
    else:
        (state / 'release').touch()
    status = child.wait(timeout=15)
    (state / 'release').touch()
    argv, makeflags = json.loads((state / 'argv').read_text())
    assert free(server) == total, f'{name}: tokens were not returned'
    return held, status, argv, makeflags


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute() or Path(sys.argv[1]).exists():
        sys.exit('usage: cross-bulk-worker-tokens.py NEW_WORK_DIRECTORY')
    work = Path(sys.argv[1])
    work.mkdir(parents=True)
    (work / 'tool').write_text(f'#!{sys.executable} -B\n' + TOOL)
    (work / 'tool').chmod(0o755)
    fifo = work / 'jobserver'
    os.mkfifo(fifo, 0o600)
    server = os.open(fifo, os.O_RDWR | os.O_NONBLOCK)
    os.write(server, b'+' * CAPACITY)

    held, status, argv, makeflags = case(work, server, fifo, 'shared')
    assert (held, status, argv) == (1, 0, []), (held, status, argv)
    assert makeflags.split() == ['-j', f'--jobserver-auth=fifo:{fifo}'], makeflags
    print('PASS shared GNU make holds one token and joins the FIFO')

    held, status, argv, makeflags = case(work, server, fifo, 'explicit', args=('-j2',))
    assert (held, status, argv, makeflags) == (2, 0, ['-j2'], ''), (held, status, argv, makeflags)
    print('PASS explicit -j2 holds two tokens')

    held, status, argv, _ = case(work, server, fifo, 'capped', jobs=3, capped='yes')
    assert (held, status, argv) == (3, 0, ['-j', '3']), (held, status, argv)
    held, status, argv, _ = case(work, server, fifo, 'unsafe', safe='no')
    assert (held, status, argv) == (1, 0, ['-j', '1']), (held, status, argv)
    print('PASS a MAKE_JOBS limit and MAKE_JOBS_SAFE=no take their tokens up front')

    held, status, argv, _ = case(work, server, fifo, 'nested', env={'EMBERBSD_BULK_WORKER_ACTIVE': str(fifo)})
    assert (held, status, argv) == (0, 0, ['-j', '1']), (held, status, argv)
    print('PASS a nested call runs serially in its caller\'s slot')

    os.read(server, CAPACITY - 2)
    held, status, argv, _ = case(work, server, fifo, 'partial', args=('-j8',), total=2)
    os.write(server, b'+' * (CAPACITY - 2))
    assert (held, status, argv) == (2, 0, ['-j2']), (held, status, argv)
    print('PASS an explicit -j8 runs with the two free tokens')

    held, status, _, _ = case(work, server, fifo, 'terminated', args=('-j3',), stop=True)
    assert held == 3 and status != 0, (held, status)
    print('PASS SIGTERM gives every token back')


if __name__ == '__main__':
    main()
