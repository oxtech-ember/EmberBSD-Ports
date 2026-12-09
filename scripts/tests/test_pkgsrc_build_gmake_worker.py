#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Check real pkgsrc BUILD_MAKE_CMD argv through bmake show-vars."""

import argparse
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import time

RUNNER = Path(__file__).resolve().parents[1] / 'cross-bulk-worker.py'
VARS = ('BUILD_MAKE_CMD', 'MAKE_PROGRAM', 'GMAKE', 'MAKE_FLAGS',
        'BUILD_MAKE_FLAGS', 'MAKE_FILE', '_MAKE_JOBS', '_MAKE_JOBS_N',
        'MAKE_JOBS_SAFE', 'MAKE_JOBS_METHOD', '_CMAKE_BUILD_TOOL',
        'CMAKE_BUILD_ARGS', 'CMAKE_INSTALL_ARGS')


def words(value):
    return shlex.split(value, posix=True)


def query(bmake, pkgsrc, makeconf, work, package, assignments, env):
    argv = [str(bmake), '-C', str(pkgsrc / package), f'MAKECONF={makeconf}',
            f'PKGSRCDIR={pkgsrc}', f'WRKOBJDIR={work}/obj', f'PACKAGES={work}/packages',
            f'PKGPATH={package}', *assignments, 'show-vars', 'VARNAMES=' + ' '.join(VARS)]
    result = subprocess.run(argv, env=env, capture_output=True, text=True, check=True)
    rows = result.stdout.splitlines()
    if len(rows) != len(VARS):
        raise AssertionError(f'show-vars returned {len(rows)} rows; expected {len(VARS)}')
    return dict(zip(VARS, rows))


def check_worker(values, *, runner, budget, sdk, fixed, safe, capped):
    command = words(values['BUILD_MAKE_CMD'])
    matches = [i for i, word in enumerate(command) if word == str(runner)]
    if len(matches) != 1:
        raise AssertionError(f'expected one worker runner in BUILD_MAKE_CMD, got {len(matches)}')
    index = matches[0]
    if command[index - 4:index] != [sys.executable, '-B', '-E', '-S']:
        raise AssertionError('worker command does not use the running host Python')
    program, gmake = words(values['MAKE_PROGRAM']), words(values['GMAKE'])
    if not program or not gmake or program[0] != gmake[0]:
        raise AssertionError('MAKE_PROGRAM does not select GMAKE')
    tail = ['run', str(budget), fixed, safe, capped, str(sdk), 'gmake']
    tail += program + words(values['MAKE_FLAGS']) + words(values['BUILD_MAKE_FLAGS'])
    tail += ['-f', values['MAKE_FILE']]
    if command[index + 1:] != tail:
        raise AssertionError('worker argv changed the make tuple, flags, or makefile')


def check_plain(values, *, gmake=None):
    command = words(values['BUILD_MAKE_CMD'])
    if str(RUNNER) in command:
        raise AssertionError('ordinary BUILD_MAKE_CMD selected the worker runner')
    program = words(values['MAKE_PROGRAM'])
    positions = [i for i in range(len(command)) if command[i:i + len(program)] == program]
    if not program or len(positions) != 1:
        raise AssertionError('could not find one selected make program in BUILD_MAKE_CMD')
    index = positions[0]
    tail = program + words(values['_MAKE_JOBS']) + words(values['MAKE_FLAGS'])
    tail += words(values['BUILD_MAKE_FLAGS']) + ['-f', values['MAKE_FILE']]
    if command[index:] != tail:
        raise AssertionError('ordinary BUILD_MAKE_CMD changed its make arguments')
    if gmake is not None and program[0] != gmake:
        raise AssertionError('manual mode did not retain the selected GNU Make')
    if gmake is None and Path(program[0]).name == 'gmake':
        raise AssertionError('bmake package unexpectedly selected GNU Make')


def check_recursive_bmake(tool, work, budget, server, env):
    worker = work / 'worker.py'
    worker.write_text(
        'from pathlib import Path\nimport sys, time\n'
        'Path(sys.argv[1] + ".started").touch()\n'
        'while not Path("release").exists(): time.sleep(0.02)\n')
    (work / 'Makefile').write_text('all:\n\t+${MAKE} -f inner.mk all\n')
    (work / 'inner.mk').write_text(
        '.if "${SDK_MARK}" != "kept value"\n.error lost make assignment\n.endif\n'
        'all: a b c d\n.for job in a b c d\n${job}:\n\t' +
        shlex.quote(sys.executable) + ' -B worker.py ${job}\n.endfor\n')
    # pkgsrc may pass its own jobserver flags through a non-recursive command.
    env = dict(env, EMBERBSD_BULK_WORKER_CAPACITY='4',
               MAKEFLAGS=r'-j 8 -J 65000,65001 SDK_MARK=kept\ value')
    with subprocess.Popen([*tool, 'all'], cwd=work, env=env, stdout=subprocess.DEVNULL,
                          stderr=subprocess.PIPE, text=True) as build:
        def started():
            return len(list(work.glob('*.started')))

        def wait_for(count):
            deadline = time.monotonic() + 10
            while started() < count and build.poll() is None and time.monotonic() < deadline:
                time.sleep(0.02)
            assert started() == count, (count, started())

        try:
            # BSD make takes the two free tokens when it starts, then keeps -j2.
            wait_for(2)
            os.write(server, b'++')
            time.sleep(0.3)
            assert started() == 2
        finally:
            (work / 'release').touch()
            _, errors = build.communicate(timeout=10)
        assert build.returncode == 0, errors
        assert 'Invalid internal option' not in errors, errors
        # Every token is back in the shared FIFO.
        assert len(os.read(server, 64)) == 4


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pkgsrc', required=True, type=Path)
    parser.add_argument('--bmake', required=True, type=Path)
    parser.add_argument('--makeconf', required=True, type=Path)
    parser.add_argument('--sdk-source', required=True, type=Path)
    parser.add_argument('--make-arg', action='append', default=[],
                        help='extra target variables passed to bmake')
    args = parser.parse_args()
    for label, path in (('pkgsrc', args.pkgsrc), ('bmake', args.bmake),
                        ('MAKECONF', args.makeconf), ('SDK source', args.sdk_source)):
        if not path.exists():
            parser.error(f'{label} does not exist: {path}')
    if not RUNNER.is_file():
        parser.error(f'worker runner does not exist: {RUNNER}')

    with tempfile.TemporaryDirectory(prefix='pkgsrc-gmake-worker.') as temporary:
        work = Path(temporary)
        budget = work / 'jobserver'
        os.mkfifo(budget, 0o600)
        server = os.open(budget, os.O_RDWR | os.O_NONBLOCK)
        os.write(server, b'++')
        env = dict(os.environ, MAKECONF=str(args.makeconf), PKGSRCDIR=str(args.pkgsrc))
        env.pop('MAKEFLAGS', None)
        env.pop('MFLAGS', None)
        worker = [f'EMBERBSD_HOST_PYTHON={sys.executable}',
                  f'EMBERBSD_SDK_SOURCE={args.sdk_source}',
                  f'EMBERBSD_BULK_WORKER_RUNNER={RUNNER}',
                  f'EMBERBSD_BULK_WORKER_BUDGET={budget}']
        def query_port(package, *extra):
            assignments = worker + args.make_arg + [
                'MAKE_JOBS=4', 'BUILD_MAKE_FLAGS=TEST_BUILD_FLAG=kept', *extra]
            return query(args.bmake, args.pkgsrc, args.makeconf, work,
                         package, assignments, env)

        base = query_port('editors/tweak', 'MAKE_JOBS_SAFE=yes')
        worker_cases = [
            (base, '4', 'yes', 'no'),
            (query_port('editors/tweak', 'MAKE_JOBS.editors/tweak=1',
                        'MAKE_JOBS_SAFE=yes', 'BUILD_MAKE_FLAGS=-j1 TEST_BUILD_FLAG=kept'),
             '1', 'yes', 'yes'),
        ]
        for values, fixed, safe, capped in worker_cases:
            check_worker(values, runner=RUNNER, budget=budget, sdk=args.sdk_source,
                         fixed=fixed, safe=safe, capped=capped)
        if 'TEST_BUILD_FLAG=kept' not in words(base['BUILD_MAKE_FLAGS']):
            raise AssertionError('BUILD_MAKE_FLAGS did not reach the selected gmake')
        print('PASS GNU Make worker, fixed limit, explicit -j, and flags')

        gmake = words(base['GMAKE'])
        tuple_args = gmake + ([] if any(x.startswith('SHELL=') for x in gmake)
                              else ['SHELL=/bin/sh'])
        tuple_case = query_port('editors/tweak', 'MAKE_JOBS_SAFE=yes',
                                'MAKE_PROGRAM=' + ' '.join(tuple_args))
        check_worker(tuple_case, runner=RUNNER, budget=budget, sdk=args.sdk_source,
                     fixed='4', safe='yes', capped='no')
        if words(tuple_case['MAKE_PROGRAM']) != tuple_args:
            raise AssertionError('GNU Make SHELL= tuple was not preserved')
        print('PASS GNU Make command tuple')

        manual = query_port('editors/tweak', 'MAKE_JOBS_SAFE=yes',
                            'MAKE_JOBS_METHOD=manual')
        check_plain(manual, gmake=words(manual['GMAKE'])[0])
        print('PASS manual GNU Make path unchanged')

        cmake = query_port('audio/fluidsynth', 'CMAKE_GENERATOR=make')
        tool = words(cmake['_CMAKE_BUILD_TOOL'])
        backend = ['gmake', *words(cmake['MAKE_PROGRAM'])]
        assert str(RUNNER) in tool and tool[-len(backend):] == backend, tool
        assert not cmake['CMAKE_BUILD_ARGS'] and not cmake['CMAKE_INSTALL_ARGS']
        grpc = query_port('net/grpc', 'CMAKE_GENERATOR=make')
        tool = words(grpc['_CMAKE_BUILD_TOOL'])
        backend = ['bmake', *words(grpc['MAKE_PROGRAM'])]
        assert str(RUNNER) in tool and tool[-len(backend):] == backend, tool
        assert not grpc['CMAKE_BUILD_ARGS'] and not grpc['CMAKE_INSTALL_ARGS']
        check_recursive_bmake(tool, work, budget, server, env)
        print('PASS recursive BSD make takes the free tokens and returns them')
        plain = query_port('net/grpc', 'CMAKE_GENERATOR=make', 'MAKE_JOBS_METHOD=manual')
        assert words(plain['_CMAKE_BUILD_TOOL']) == words(plain['MAKE_PROGRAM'])
        assert words(plain['CMAKE_BUILD_ARGS']) == ['-j', plain['_MAKE_JOBS_N']]
        custom = query_port('net/grpc', 'CMAKE_GENERATOR=make', '_CMAKE_BUILD_TOOL=custom-tool')
        assert custom['_CMAKE_BUILD_TOOL'] == 'custom-tool'
        assert words(custom['CMAKE_BUILD_ARGS']) == ['-j', custom['_MAKE_JOBS_N']]
        print('PASS CMake GNU Make worker and explicit build tool')

        native = query_port('archivers/bzip2')
        check_plain(native)
        print('PASS bmake package path unchanged')


if __name__ == '__main__':
    main()
