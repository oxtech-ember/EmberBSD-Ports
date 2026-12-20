#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Exercise the selected SDK/Ninja boundary, explicit limits and interrupted stages."""

import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

RUNNER = Path(__file__).resolve().parents[1] / 'cross-bulk-worker.py'
SDK = os.environ.get('EMBERBSD_SDK_SOURCE')
NINJA = shutil.which('ninja')
CAPACITY = 2


@unittest.skipUnless(SDK, 'select EMBERBSD_SDK_SOURCE')
class WorkerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='ninja worker ')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        controller = tempfile.TemporaryDirectory(prefix='bulk-worker-fifo-')
        self.addCleanup(controller.cleanup)
        self.fifo = Path(controller.name) / 'jobserver'
        os.mkfifo(self.fifo, 0o600)
        self.server = os.open(self.fifo, os.O_RDWR | os.O_NONBLOCK)
        self.addCleanup(os.close, self.server)
        os.write(self.server, b'+' * CAPACITY)
        self.env = {**os.environ, 'EMBERBSD_BULK_WORKER_CAPACITY': str(CAPACITY)}
        for name in ('MAKEFLAGS', 'MFLAGS', 'GNUMAKEFLAGS', 'EMBERBSD_BULK_WORKER_ACTIVE'):
            self.env.pop(name, None)
        self.log = self.root / 'call.json'
        self.fake = self.root / 'test-ninja'
        self.fake.write_text(f'#!{sys.executable}\nimport json, os, sys\n'
                             'if sys.argv[1:] == ["--version"]:\n'
                             '    print(os.environ["TEST_VERSION"])\n'
                             'else:\n'
                             '    with open(os.environ["TEST_CALL"], "w") as f:\n'
                             '        json.dump([sys.argv[1:], os.environ.get("MAKEFLAGS")], f)\n')
        self.fake.chmod(0o755)

    def argv(self, command, *, engine='ninja', fixed=2, safe='yes', capped='no'):
        return [sys.executable, '-B', str(RUNNER), 'run', str(self.fifo), str(fixed),
                safe, capped, SDK, engine, *map(str, command)]

    def run_fake(self, *flags, version='1.13.2', inherited=None, **policy):
        env = dict(self.env, TEST_VERSION=version, TEST_CALL=str(self.log))
        env.pop('MAKEFLAGS', None)
        if inherited is not None:
            env['MAKEFLAGS'] = inherited
        subprocess.run(self.argv([self.fake, *flags], **policy), env=env, check=True)
        return json.loads(self.log.read_text())

    def free_tokens(self):
        try:
            tokens = os.read(self.server, CAPACITY + 1)
        except BlockingIOError:
            return 0
        os.write(self.server, tokens)
        return len(tokens)

    def test_heavy_worker_limits_explicit_jobs_and_releases_the_fifo(self):
        self.env['EMBERBSD_BULK_WORKER_HEAVY'] = 'yes'
        args, flags = self.run_fake('-j99')
        self.assertGreaterEqual(int(args[0][2:]), 1)
        self.assertLessEqual(int(args[0][2:]), CAPACITY)
        self.assertIsNone(flags)
        self.assertEqual(self.free_tokens(), CAPACITY)
        self.assertEqual(self.run_fake(safe='no'), [['-j', '1'], None])

    def test_cargo_joins_the_fifo_without_overriding_the_job_count(self):
        self.env.update(CARGO_BUILD_JOBS='99', CARGO_MAKEFLAGS='-j99')
        self.fake.write_text(f'#!{sys.executable}\nimport os,json,sys\n'
            'with open(os.environ["TEST_CALL"], "w") as f:\n'
            '    json.dump([sys.argv[1:], os.getenv("MAKEFLAGS"), os.getenv("CARGO_BUILD_JOBS"), '
            'os.getenv("CARGO_MAKEFLAGS")], f)\n')
        args = ['run', '--', 'build', '--offline']
        self.assertEqual(self.run_fake(*args, engine='cargo'),
                         [args, f'-j --jobserver-auth=fifo:{self.fifo}', None, None])
        self.assertEqual(self.run_fake(*args, engine='cargo', safe='no'), [args, None, '1', None])
        self.assertEqual(self.run_fake(*args, engine='cargo', capped='yes'), [args, None, '2', None])
        self.assertEqual(self.free_tokens(), CAPACITY)

    def test_b2_reserves_available_slots(self):
        self.assertEqual(self.run_fake('stage', engine='b2', fixed=1),
                         [['-j', '2', 'stage'], None])
        self.assertEqual(self.run_fake('install', engine='b2', safe='no'),
                         [['-j', '1', 'install'], None])
        self.assertEqual(self.run_fake(engine='b2', fixed=1, capped='yes'),
                         [['-j', '1'], None])
        reserved = os.read(self.server, 1)
        try:
            self.assertEqual(self.run_fake('-j8', engine='b2'), [['-j1'], None])
        finally:
            os.write(self.server, reserved)
        self.assertEqual(self.free_tokens(), CAPACITY)

    def test_fixed_package_limits(self):
        self.assertEqual(self.run_fake(safe='no'), [['-j', '1'], None])
        self.assertEqual(self.run_fake(fixed=1, capped='yes'), [['-j', '1'], None])
        self.assertEqual(self.run_fake(fixed=7, capped='yes'), [['-j', '2'], None])
        self.assertEqual(self.run_fake('-v', '-j1'), [['-v', '-j1'], None])
        self.assertEqual(self.run_fake('-j', '4', '-v'), [['-j', '2', '-v'], None])

    def test_inherited_options_and_assignments_survive_the_new_budget(self):
        value = r'A=some\ -j99\ arg'
        original = f'-r -j 2 -J 15,16 {value} --jobserver-auth=fifo:stale -- B=-j6'
        args, flags = self.run_fake('-v', inherited=original, safe='')
        self.assertEqual(args, ['-v'])
        self.assertTrue(flags.startswith(f'-r {value} -j --jobserver-auth=fifo:'))
        self.assertTrue(flags.endswith(' -- B=-j6'))
        self.assertNotIn('stale', flags)
        self.assertEqual(self.run_fake('-j1', inherited=original), [['-j1'], original])

    def test_bmake_assignment_is_not_a_gnu_make_flag_word(self):
        assignment = 'DEPENDS_TARGET=emberbsd-refuse-unpreflighted-dependency'
        _, flags = self.run_fake(inherited=f'{assignment} -j2')
        self.assertTrue(flags.split()[0].startswith('-'))
        self.assertIn(assignment, flags.split())
        self.assertIn('--jobserver-auth=fifo:', flags)

        _, flags = self.run_fake(inherited=f'kn {assignment} -j2')
        self.assertEqual(flags.split()[0], 'kn')

    def test_spaced_work_path_uses_the_controller_fifo(self):
        env = dict(self.env, TMPDIR=str(self.root), TEST_VERSION='1.13.2', TEST_CALL=str(self.log))
        subprocess.run(self.argv([self.fake]), cwd=self.root, env=env, check=True)
        self.assertEqual(json.loads(self.log.read_text()),
                         [[], f'-j --jobserver-auth=fifo:{self.fifo}'])
        self.assertEqual(self.free_tokens(), CAPACITY)

    def test_nested_pkgsrc_invocation_runs_in_its_parent_slot(self):
        outer = self.root / 'outer'
        nested = self.argv([self.fake, '-j5'])
        outer.write_text(f'#!{sys.executable}\nimport subprocess, sys\n'
                         'if sys.argv[1:] == ["--version"]:\n    print("1.13.2")\n'
                         f'else:\n    sys.exit(subprocess.run({nested!r}, timeout=15).returncode)\n')
        outer.chmod(0o755)
        env = dict(self.env, TEST_VERSION='1.13.2', TEST_CALL=str(self.log))
        subprocess.run(self.argv([outer]), env=env, check=True, timeout=30)
        self.assertEqual(json.loads(self.log.read_text())[0], ['-j1'])

    @unittest.skipUnless(shutil.which('bmake'), 'select SDK BSD make')
    def test_bmake_arguments_keep_the_worker_limit(self):
        for options, jobs in [(['-kj8'], 2), (['-j', '0x8'], 2), (['-j1'], 1),
                              (['-sjC'], 2), (['-j', '8C'], 2)]:
            with self.subTest(options=options):
                command = [shutil.which('bmake'), *options, '-r', '-f', os.devnull, '-V', '.MAKE.JOBS']
                result = subprocess.run(self.argv(command, engine='bmake'), cwd=self.root,
                                        check=True, capture_output=True, text=True, env=self.env)
                self.assertEqual(result.stdout.strip(), str(jobs))

    @unittest.skipUnless(shutil.which('bmake'), 'select SDK BSD make')
    def test_bmake_failure_releases_its_jobserver(self):
        (self.root / 'Makefile').write_text('bad:\n\t@false\nok:\n\t@true\n')
        make = shutil.which('bmake')
        for target, success in [('bad', False), ('ok', True)]:
            result = subprocess.run(self.argv([make, target], engine='bmake'), cwd=self.root,
                                    capture_output=True, text=True, env=self.env)
            self.assertEqual(result.returncode == 0, success, result.stderr)
            self.assertEqual(self.free_tokens(), CAPACITY)

    @unittest.skipUnless(shutil.which('gmake'), 'select GNU Make')
    def test_gmake_arguments_keep_the_worker_limit(self):
        (self.root / 'Makefile').write_text('all:\n\t@echo "$(MAKEFLAGS)"\n')
        for options, jobs in [(['-kj8'], 2), (['-kj1'], 1), (['--jobs=9'], 2),
                              (['--jobs', '1'], 1), (['-krj'], 2)]:
            with self.subTest(options=options):
                result = subprocess.run(self.argv([shutil.which('gmake'), *options], engine='gmake'),
                                        cwd=self.root, check=True, capture_output=True, text=True,
                                        env=dict(self.env, GNUMAKEFLAGS='-j8'))
                self.assertIn(f'-j{jobs}', result.stdout.split())
                self.assertNotIn('resetting jobserver', result.stderr)

    @unittest.skipUnless(shutil.which('gmake'), 'select GNU Make')
    def test_recursive_gmake_uses_tokens_returned_by_another_worker(self):
        make = shutil.which('gmake')
        version = subprocess.check_output([make, '--version'], text=True).splitlines()[0]
        if tuple(map(int, version.split()[-1].split('.')[:2])) < (4, 4):
            self.skipTest('GNU Make 4.4 or newer provides the FIFO jobserver')
        script = self.root / 'hold.py'
        script.write_text('from pathlib import Path\nimport sys, time\n'
                          'Path(sys.argv[1]).touch()\n'
                          'while not Path("release").exists(): time.sleep(0.02)\n')
        command = shlex.join([sys.executable, '-B', str(script)])
        (self.root / 'Makefile').write_text(
            'all:\n\t+$(MAKE) leaves\nleaves: task1 task2 task3 task4 task5\n'
            f'task%:\n\t@{command} $@\n')
        # A peer has one of the controller's tokens while GNU make starts.
        peer_token = os.read(self.server, 1)
        with subprocess.Popen(self.argv([make], engine='gmake'), cwd=self.root, env=self.env,
                              stdout=subprocess.DEVNULL) as child:
            def waiting(count):
                deadline = time.monotonic() + 15
                while len(list(self.root.glob('task*'))) < count:
                    self.assertIsNone(child.poll(), 'GNU Make exited before the jobs started')
                    self.assertLess(time.monotonic(), deadline, 'GNU Make did not start enough jobs')
                    time.sleep(0.02)
                self.assertEqual(len(list(self.root.glob('task*'))), count)
            try:
                waiting(1)
                self.assertEqual(self.free_tokens(), 0)
                os.write(self.server, peer_token)
                peer_token = b''
                waiting(2)
            finally:
                if peer_token:
                    os.write(self.server, peer_token)
                (self.root / 'release').touch()
            self.assertEqual(child.wait(timeout=15), 0)
        self.assertEqual(self.free_tokens(), CAPACITY)

    def test_fixed_and_shared_invocations_return_reserved_tokens_on_failure(self):
        self.fake.write_text(f'#!{sys.executable}\nimport pathlib, sys, time\n'
                             'if sys.argv[1:] == ["--version"]:\n    print("1.13.2")\n'
                             'else:\n    pathlib.Path("started").touch()\n'
                             '    while not pathlib.Path("release").exists(): time.sleep(0.025)\n'
                             '    sys.exit(17)\n')
        for arguments, policy, held in [([], {}, 1), (['-j1'], {}, 1),
                                        ([], {'safe': 'no'}, 1), ([], {'capped': 'yes'}, 2)]:
            with self.subTest(arguments=arguments, policy=policy):
                with subprocess.Popen(self.argv([self.fake, *arguments], **policy), cwd=self.root,
                                      env=self.env) as proc:
                    try:
                        deadline = time.monotonic() + 30
                        while not (self.root / 'started').exists():
                            self.assertIsNone(proc.poll())
                            self.assertLess(time.monotonic(), deadline)
                            time.sleep(0.025)
                        self.assertEqual(self.free_tokens(), CAPACITY - held)
                    finally:
                        (self.root / 'release').touch()
                    self.assertEqual(proc.wait(timeout=15), 17)
                self.assertEqual(self.free_tokens(), CAPACITY)
                (self.root / 'release').unlink()
                (self.root / 'started').unlink()

    @unittest.skipUnless(NINJA, 'select Ninja from the host prefix')
    def test_noop_and_interruption_release_the_fifo(self):
        script = self.root / 'command.py'
        script.write_text('import pathlib,time\np=pathlib.Path(".")\n'
                          'with open("calls", "a") as f: f.write("run\\n")\n'
                          'if (p/"hold").exists():\n'
                          '    (p/"started").touch()\n    time.sleep(60)\n(p/"result").touch()\n')
        cmd = shlex.join([sys.executable, '-B', str(script)]).replace('$', '$$')
        (self.root / 'build.ninja').write_text(f'rule run\n  command = {cmd}\nbuild result: run\n')
        for _ in range(2):
            subprocess.run(self.argv([NINJA]), cwd=self.root, check=True, capture_output=True, env=self.env)
        self.assertEqual((self.root / 'calls').read_text(), 'run\n')
        (self.root / 'result').unlink()
        (self.root / 'hold').touch()
        proc = subprocess.Popen(self.argv([NINJA]), cwd=self.root, start_new_session=True, env=self.env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 30
            while not (self.root / 'started').exists():
                self.assertIsNone(proc.poll())
                self.assertLess(time.monotonic(), deadline)
                time.sleep(0.03)
            proc.send_signal(signal.SIGTERM)
            self.assertNotEqual(proc.wait(timeout=12), 0)
            self.assertEqual(self.free_tokens(), CAPACITY)
            (self.root / 'hold').unlink()
            subprocess.run(self.argv([NINJA]), cwd=self.root, check=True, capture_output=True, env=self.env)
            self.assertTrue((self.root / 'result').is_file())
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()


if __name__ == '__main__':
    unittest.main()
