#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check parallel stage metadata collection, locking, and retirement."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'cross-bulk.sh'


class StageLockCollectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='cross-bulk-stage-lock-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.scripts = self.root / 'scripts'
        self.scripts.mkdir()
        shutil.copy2(SOURCE, self.scripts / 'cross-bulk.sh')
        (self.scripts / 'cross-bulk.sh').chmod(0o755)
        shutil.copy2(SOURCE.with_name('native-package-current.sh'),
                     self.scripts / 'native-package-current.sh')
        for name in ('pkgsrc-export-stage.py', 'pkgsrc-source-identity.py'):
            shutil.copy2(SOURCE.with_name(name), self.scripts / name)
        self.pkgsrc = self.root / 'pkgsrc'
        for path in ('pkgtools/pkg_install', 'tools/echo', 'text/alpha', 'text/beta', 'text/gamma'):
            directory = self.pkgsrc / path
            directory.mkdir(parents=True)
            (directory / 'Makefile').write_text('# stage metadata fixture\n')
        self.state = self.root / 'state'
        self.state.mkdir()
        self.nodes = ['tools/echo@native', 'text/alpha', 'text/beta', 'text/gamma']
        (self.state / 'order').write_text(''.join(node + '\n' for node in self.nodes))
        (self.state / 'edges').write_text(''.join(f'{node} {node}\n' for node in self.nodes) +
                                           'tools/echo@native text/beta\n')
        for name in ('done', 'failed', 'blocked', 'skipped'):
            (self.state / name).write_text('')
        self.host_python = Path(sys.executable).resolve()
        self.sdk = self.root / 'sdk'
        (self.sdk / 'scripts').mkdir(parents=True)
        (self.sdk / 'scripts/resolve-jobs.py').write_text(
            'import sys\nprint(2)\n')
        self.fake_bmake = self.root / 'bmake.py'
        self.fake_bmake.write_text(textwrap.dedent(r'''\
            #!/usr/bin/env python3
            import fcntl, json, os, pathlib, sys, time
            args = sys.argv[1:]
            def value(prefix):
                if prefix == '-C': return ''
                for item in args:
                    if item.startswith(prefix): return item.split('=', 1)[1]
                return ''
            directory = value('-C')
            # -C is normally a two-word option.
            if not directory and '-C' in args: directory = args[args.index('-C') + 1]
            path = os.path.relpath(directory, os.environ['PKGSRCDIR'])
            if path.startswith('..'): path = 'pkgtools/pkg_install'
            cross_native = 'USE_CROSS_COMPILE=no' in args
            native = path.endswith('/pkg_install') or path == 'pkgtools/pkg_install'
            varname = value('VARNAME=')
            varnames = value('VARNAMES=')
            if (varname in ('EMBERBSD_HOST_PYTHON', 'EMBERBSD_NATIVE_TOOLSET_VERIFIED') or
                    'EMBERBSD_HOST_PYTHON' in varnames.split()):
                with open(os.environ['TEST_METADATA_LOG'], 'a') as log:
                    log.write(('show-var ' if varname else 'show-vars ') + (varname or varnames) + '\n')
            if varname == 'EMBERBSD_NATIVE_TOOLSET_VERIFIED':
                print('fixture-native-toolset'); raise SystemExit(0)
            if 'EMBERBSD_NATIVE_TOOLSET_VERIFIED' in varnames.split():
                assert 'EMBERBSD_NATIVE_TOOLSET_REFRESH=yes' in args
            if native:
                values = {
                    'EMBERBSD_NATIVE_TOOLSET_VERIFIED': 'fixture-native-toolset',
                    'NATIVE_PKG_ADD_CMD': os.environ['TEST_PKG_ADD'],
                    'PKG_INFO': os.environ['TEST_PKG_INFO'] + ' -K ' +
                                os.environ['TEST_NATIVE_DB' if cross_native else 'TEST_TARGET_DB'],
                    'HOST_PKG_INFO': os.environ['TEST_PKG_INFO'] + ' -K ' + os.environ['TEST_NATIVE_DB'],
                    'CROSSTARGETSETTINGS': 'CROSS_TEST_SETTING=yes',
                    '_PKG_DBDIR': os.environ['TEST_TARGET_DB'],
                    '_HOST_PKG_DBDIR': os.environ['TEST_NATIVE_DB'],
                    'PACKAGES': os.environ['TEST_PACKAGES'],
                    'WRKOBJDIR': '',
                    'EMBERBSD_HOST_PYTHON': os.environ['TEST_HOST_PYTHON'],
                    'EMBERBSD_SDK_SOURCE': os.environ['TEST_SDK'],
                    'OPSYS': 'NetBSD',
                    'MACHINE_ARCH': 'x86_64',
                    'MACHINE_GNU_PLATFORM': 'x86_64--netbsd',
                }
                if varname:
                    print(values.get(varname, '')); raise SystemExit(0)
                if varnames:
                    for name in varnames.split(): print(values.get(name, ''))
                    raise SystemExit(0)
            if 'show-vars' not in args and 'show-var' not in args:
                raise SystemExit(0)
            if not varnames:
                print(''); raise SystemExit(0)
            stage_lock = os.environ.get('TEST_EXPORT_LOCK')
            if stage_lock:
                with open(stage_lock, 'r+') as reader:
                    if not os.path.samestat(os.fstat(8), os.fstat(reader.fileno())):
                        raise RuntimeError('The child did not inherit the export lock')
                    try:
                        fcntl.flock(reader, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except BlockingIOError:
                        pass
                    else:
                        raise RuntimeError('The child can take an exclusive stage lock')
                    fcntl.flock(reader, fcntl.LOCK_SH | fcntl.LOCK_NB)
                    pathlib.Path(os.environ['TEST_EXPORT_OBSERVED']).touch()
            query_started = time.monotonic()
            counter = pathlib.Path(os.environ['TEST_COUNTER'])
            lock_path = pathlib.Path(str(counter) + '.lock')
            with lock_path.open('a') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                state = json.loads(counter.read_text() or '{"running":0,"maximum":0,"finished":[]}')
                state['running'] += 1
                state['maximum'] = max(state['maximum'], state['running'])
                state['started'] = state.get('started', []) + [path]
                state['timings'] = state.get('timings', []) + [{'path': path, 'start': query_started}]
                counter.write_text(json.dumps(state))
            delay = float(os.environ.get('TEST_QUERY_DELAY', '.02'))
            if path in os.environ.get('TEST_SLOW_PATHS', '').split():
                delay = float(os.environ.get('TEST_SLOW_QUERY_DELAY', '.40'))
            if path == os.environ.get('TEST_FAIL_PATH'):
                delay = float(os.environ.get('TEST_FAIL_QUERY_DELAY', '.02'))
            time.sleep(delay)
            names = varnames.split()
            base = path.rsplit('/', 1)[-1]
            role = 'native' if cross_native else 'target'
            wrkdir = os.path.join(os.environ['TEST_WORK'], path.replace('/', '_'), role)
            values = {
                'PKGNAME': base + '-1.0',
                'WRKDIR': wrkdir,
                'PKG_SKIP_REASON': '',
                'DEPENDS': 'beta>=1:../../text/beta' if path == 'text/alpha' else '',
                'PKGBASE': base,
                'PKGVERSION_NOREV': '1.0',
                'PKGFILE': os.path.join(os.environ['TEST_PACKAGES'], 'All', base + '-1.0.tgz'),
                'WRKOBJDIR': os.environ['TEST_WORK'],
                '.MAKE.MAKEFILES': os.path.join(directory, 'Makefile'),
                '.CURDIR': directory,
                'EMBERBSD_HOST_PYTHON': os.environ['TEST_HOST_PYTHON'],
                'EMBERBSD_SDK_SOURCE': os.environ['TEST_SDK'],
            }
            if os.getenv('TEST_REPLACE_OPTION') and role == 'target':
                options = pathlib.Path(value('PBULK_CACHE_DIRECTORY='))
                options.mkdir(parents=True, exist_ok=True)
                provider = options / 'build-options.shared'
                # Model a second query publishing the same options after
                # the first reader recorded its makefile signatures.
                if base == 'alpha' and provider.exists() and os.getenv('TEST_MOVE_WORK'):
                    values['WRKDIR'] += '-moved'
                if not provider.exists() or base == 'beta':
                    tmp = provider.with_suffix('.tmp')
                    tmp.write_text('PKG_BUILD_OPTIONS.shared=small\n')
                    tmp.replace(provider)
                values['_EMBER_OPTION_INPUTS'] = 'shared'
            output = [values.get(name, '') for name in names]
            with lock_path.open('a') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                state = json.loads(counter.read_text())
                if path == os.environ.get('TEST_FAIL_PATH'):
                    state['running_when_failed'] = state['running']
                state['running'] -= 1
                state['finished'] = state.get('finished', []) + [path + ':' + role + ':' +
                    ('crossfed' if 'CROSS_TEST_SETTING=yes' in args else 'plain')]
                for timing in state['timings']:
                    if timing['path'] == path and 'end' not in timing:
                        timing['end'] = time.monotonic()
                        break
                counter.write_text(json.dumps(state))
            if path == os.environ.get('TEST_FAIL_PATH'):
                raise SystemExit(1)
            print('\n'.join(output))
        '''.replace('\\\n', '')))
        self.fake_bmake.chmod(0o755)
        self.pkg_info = self.root / 'pkg_info'
        self.pkg_info.write_text('#!/bin/sh\nexit 1\n')
        self.pkg_info.chmod(0o755)
        self.pkg_add = self.root / 'pkg_add'
        self.pkg_add.write_text('#!/bin/sh\nexit 0\n')
        self.pkg_add.chmod(0o755)
        self.packages = self.root / 'packages'
        self.packages.mkdir()
        self.work = self.root / 'work'
        self.native_db = self.root / 'native-db'
        self.target_db = self.root / 'target-db'
        self.native_db.mkdir(); self.target_db.mkdir()
        self.makeconf = self.root / 'mk.conf'
        self.makeconf.write_text('# fixture\n')
        self.counter = self.root / 'queries.json'
        self.counter.write_text('{"running":0,"maximum":0,"started":[],"finished":[]}')
        self.supervisor = self.scripts / 'stage-context-supervisor.py'
        self.supervisor.write_text(textwrap.dedent('''\
            import json, os, pathlib, signal, sys
            args=sys.argv[1:]
            lock=pathlib.Path(args[args.index('--locks')+1])
            pathlib.Path(os.environ['TEST_LOCKS']).write_text(lock.read_text())
            databases = [args[i + 1] for i, arg in enumerate(args) if arg == '--prefix-database']
            lock.with_name('observed-databases.json').write_text(json.dumps(databases))
            if os.environ.get('TEST_STOP_CONTROLLER') == 'yes':
                os.kill(os.getppid(), signal.SIGTERM)
            raise SystemExit(int(os.environ.get('TEST_SUPERVISOR_STATUS', '97')))
        '''))

    def run_build(self, fail_path='', package=None, shell=None, extra_env=None, selected=False):
        env = dict(os.environ)
        env.pop('CROSS_BULK_RETIRE_STAGE', None)
        env.update({
            'BMAKE': str(self.fake_bmake), 'MAKECONF': str(self.makeconf),
            'PKGSRCDIR': str(self.pkgsrc), 'CROSS_BULK_CPUS': '2',
            'CROSS_BULK_JOBS': '2', 'CROSS_BULK_SHARED_BUILD': 'no',
            'CROSS_BULK_VARS_CACHE': 'no',
            'TEST_HOST_PYTHON': str(self.host_python), 'TEST_SDK': str(self.sdk),
            'TEST_PKG_ADD': str(self.pkg_add), 'TEST_PKG_INFO': str(self.pkg_info),
            'TEST_TARGET_DB': str(self.target_db), 'TEST_NATIVE_DB': str(self.native_db),
            'TEST_PACKAGES': str(self.packages), 'TEST_WORK': str(self.work),
            'TEST_COUNTER': str(self.counter), 'TEST_LOCKS': str(self.root / 'locks.tsv'),
            'TEST_METADATA_LOG': str(self.root / 'metadata.log'),
            'TEST_FAIL_PATH': fail_path, 'TEST_FAIL_QUERY_DELAY': '.40',
            'TEST_SLOW_PATHS': 'text/beta text/gamma', 'TEST_SLOW_QUERY_DELAY': '.40',
        })
        if selected:
            roots = self.root / 'roots'
            roots.write_text('text/alpha\n')
            operation = ['selected-build', str(roots)]
        else:
            operation = ['package', package] if package else ['build', str(self.state / 'order')]
        command = [str(self.scripts / 'cross-bulk.sh'), *operation, str(self.state)]
        shell = shell or os.environ.get('CROSS_BULK_TEST_SHELL')
        if shell:
            env['CROSS_BULK_SHELL'] = shell
            command.insert(0, shell)
        env.update(extra_env or {})
        return subprocess.run(command, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                              timeout=60)

    def test_staged_order_workers_inherit_selected_python(self):
        stage = self.export_stage('e')
        shutil.rmtree(stage / 'pkgsrc')
        self.pkgsrc.rename(stage / 'pkgsrc')
        self.pkgsrc = stage / 'pkgsrc'
        lock = stage.parent / ('.lock-' + stage.name)
        lock.touch()
        roots = self.root / 'roots'
        roots.write_text('text/alpha\n')
        env = dict(os.environ)
        env.update({
            'BMAKE': str(self.fake_bmake), 'MAKECONF': str(self.makeconf),
            'PKGSRCDIR': str(self.pkgsrc), 'CROSS_BULK_CPUS': '2',
            'CROSS_BULK_JOBS': '2', 'CROSS_BULK_VARS_CACHE': 'no',
            'host_python': '/untrusted/python', 'sdk_source': '/untrusted/sdk',
            'stage_python': '/untrusted/stage-python', 'HOST_PYTHON': '/untrusted/HOST_PYTHON',
            'SDK_SOURCE': '/untrusted/SDK_SOURCE', 'STAGE_PYTHON': '/untrusted/STAGE_PYTHON',
            'CROSS_BULK_STAGE_HOST_PYTHON': '/untrusted/injected-controller-context',
            'TEST_HOST_PYTHON': str(self.host_python), 'TEST_SDK': str(self.sdk),
            'TEST_PKG_ADD': str(self.pkg_add), 'TEST_PKG_INFO': str(self.pkg_info),
            'TEST_TARGET_DB': str(self.target_db), 'TEST_NATIVE_DB': str(self.native_db),
            'TEST_PACKAGES': str(self.packages), 'TEST_WORK': str(self.work),
            'TEST_COUNTER': str(self.counter), 'TEST_METADATA_LOG': str(self.root / 'metadata.log'),
            'TEST_EXPORT_LOCK': str(lock), 'TEST_EXPORT_OBSERVED': str(self.root / 'export-lock-observed'),
            'CROSS_BULK_TEST_SHELL': os.environ.get('CROSS_BULK_TEST_SHELL', shutil.which('mksh') or shutil.which('sh')),
        })
        result = subprocess.run(
            [env['CROSS_BULK_TEST_SHELL'], str(self.scripts / 'cross-bulk.sh'),
             'order', str(roots), str(self.root / 'ordered-state')],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertTrue((self.root / 'export-lock-observed').is_file(), result.stdout)
        self.assertEqual((self.root / 'metadata.log').read_text().splitlines(), [
            'show-vars EMBERBSD_HOST_PYTHON EMBERBSD_SDK_SOURCE EMBERBSD_NATIVE_TOOLSET_VERIFIED'])
        self.assertEqual((self.root / 'ordered-state/order').read_text().splitlines(),
                         ['text/beta', 'text/alpha'])

    def test_holds_export_inode_during_child_queries_and_releases_it(self):
        shell = os.environ.get('CROSS_BULK_TEST_SHELL') or shutil.which('mksh') or shutil.which('sh')
        self.assertIsNotNone(shell)
        stage = self.root / 'pkgsrc-stage' / ('a' * 64)
        stage.mkdir(parents=True)
        self.pkgsrc.rename(stage / 'pkgsrc')
        self.pkgsrc = stage / 'pkgsrc'
        (stage / 'pkgsrc-export.json').write_text('{}')
        lock = stage.parent / ('.lock-' + stage.name)
        lock.touch()
        inode = lock.stat()
        observed = self.root / 'export-lock-observed'
        result = self.run_build(shell=shell, extra_env={
            'TEST_EXPORT_LOCK': str(lock),
            'TEST_EXPORT_OBSERVED': str(observed),
        })
        self.assertEqual(result.returncode, 97, result.stdout)
        self.assertTrue(observed.is_file(), result.stdout)
        self.assertEqual((self.root / 'metadata.log').read_text().splitlines(), [
            'show-vars EMBERBSD_HOST_PYTHON EMBERBSD_SDK_SOURCE EMBERBSD_NATIVE_TOOLSET_VERIFIED '
            'NATIVE_PKG_ADD_CMD PKG_INFO CROSSTARGETSETTINGS _PKG_DBDIR WRKOBJDIR PACKAGES '
            '_HOST_PKG_DBDIR HOST_PKG_INFO'])
        with lock.open('r+') as reader:
            self.assertTrue(os.path.samestat(inode, os.fstat(reader.fileno())))
            fcntl.flock(reader, fcntl.LOCK_EX | fcntl.LOCK_NB)

        # A keyed tree that lost its receipt must not run as a plain tree.
        (stage / 'pkgsrc-export.json').unlink()
        result = self.run_build(shell=shell, extra_env={'PKGSRCDIR': str(self.pkgsrc) + '/.'})
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn('Cannot hold the pkgsrc export stage', result.stdout)

    def export_stage(self, key, parent=None):
        stage = (parent or self.root / 'pkgsrc-stage') / (key * 64)
        pkgsrc = stage / 'pkgsrc'
        (pkgsrc / 'net/libfetch/files').mkdir(parents=True)
        upstream = key * 40
        (pkgsrc / 'EMBERBSD-PKGSRC-REVISION').write_text(upstream + '\n')
        inputs = {'api': 1, 'upstream': upstream, 'files': {}, 'trees': {}}
        digest = hashlib.sha256(json.dumps(inputs, sort_keys=True, separators=(',', ':')).encode())
        receipt = {
            'format': 'emberbsd-pkgsrc-shared-export',
            'version': 5,
            'identity': {
                'api': 1, 'ports_commit': key * 40, 'upstream': upstream,
                'export_inputs_sha256': digest.hexdigest(),
                'patch': {'path': str(self.fake_bmake), 'sha256': '0' * 64},
            },
            'inputs': inputs,
            'material': {'net/libfetch/files': {}},
        }
        (stage / 'pkgsrc-export.json').write_text(json.dumps(receipt))
        return stage

    def retirement_stages(self):
        current = self.export_stage('a')
        for path in self.pkgsrc.iterdir():
            path.rename(current / 'pkgsrc' / path.name)
        self.pkgsrc.rmdir()
        self.pkgsrc = current / 'pkgsrc'
        return current, self.export_stage('b'), self.export_stage('c')

    def run_retire(self, current, previous):
        return subprocess.run(
            [str(self.host_python), '-B', str(self.scripts / 'pkgsrc-export-stage.py'),
             'retire', str(current), str(previous)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=10)

    def test_plain_tree_refuses_retirement_before_starting_build(self):
        previous = self.export_stage('b')
        result = self.run_build(extra_env={'CROSS_BULK_RETIRE_STAGE': str(previous)})
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn('CROSS_BULK_RETIRE_STAGE', result.stdout)
        self.assertFalse((self.root / 'locks.tsv').exists(), result.stdout)
        self.assertEqual(json.loads(self.counter.read_text())['started'], [])
        self.assertTrue(previous.is_dir())

    def test_success_retires_only_the_requested_export(self):
        current, previous, unrelated = self.retirement_stages()
        env = {'TEST_SUPERVISOR_STATUS': '0', 'CROSS_BULK_RETIRE_STAGE': str(previous)}
        result = self.run_build(extra_env=env)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertTrue(current.is_dir())
        self.assertFalse(previous.exists())
        self.assertTrue(unrelated.is_dir())

    def test_selected_build_retires_the_requested_export(self):
        current, previous, unrelated = self.retirement_stages()
        env = {'TEST_SUPERVISOR_STATUS': '0', 'CROSS_BULK_RETIRE_STAGE': str(previous)}
        result = self.run_build(extra_env=env, selected=True)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertTrue(current.is_dir())
        self.assertFalse(previous.exists())
        self.assertTrue(unrelated.is_dir())

    def test_failure_and_busy_reader_keep_the_previous_export(self):
        current, previous, unrelated = self.retirement_stages()
        env = {'CROSS_BULK_RETIRE_STAGE': str(previous)}
        failed = self.run_build(extra_env=env)
        self.assertEqual(failed.returncode, 97, failed.stdout)
        self.assertTrue(previous.is_dir())

        env['TEST_SUPERVISOR_STATUS'] = '0'
        lock = previous.with_name('.lock-' + previous.name)
        with lock.open('a') as reader:
            fcntl.flock(reader, fcntl.LOCK_SH)
            busy = self.run_build(extra_env=env)
            self.assertEqual(busy.returncode, 0, busy.stdout)
            self.assertTrue(previous.is_dir())

        retry = self.run_build(extra_env=env)
        self.assertEqual(retry.returncode, 0, retry.stdout)
        self.assertFalse(previous.exists())
        self.assertTrue(current.is_dir())
        self.assertTrue(unrelated.is_dir())
        repeat = self.run_build(extra_env=env)
        self.assertEqual(repeat.returncode, 0, repeat.stdout)

    def test_stopped_controller_keeps_the_previous_export(self):
        current, previous, unrelated = self.retirement_stages()
        result = self.run_build(extra_env={
            'CROSS_BULK_RETIRE_STAGE': str(previous),
            'TEST_SUPERVISOR_STATUS': '0', 'TEST_STOP_CONTROLLER': 'yes',
        })
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue((self.root / 'locks.tsv').is_file(), result.stdout)
        for stage in (current, previous, unrelated):
            self.assertTrue(stage.is_dir())

    def test_retire_refuses_the_current_export_a_foreign_export_and_invalid_receipts(self):
        current, previous, unrelated = self.retirement_stages()
        foreign = self.export_stage('d', self.root / 'other-root')
        (previous / 'pkgsrc-export.json').write_text('{}')
        cases = ((current, 'different sibling'), (foreign, 'different sibling'),
                 (previous, 'invalid shared pkgsrc export receipt'))
        for candidate, diagnostic in cases:
            with self.subTest(candidate=candidate):
                result = self.run_retire(current, candidate)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn(diagnostic, result.stdout)
                for stage in (current, previous, unrelated, foreign):
                    self.assertTrue(stage.is_dir())

    def test_retire_reports_only_the_requested_exports_interrupted_removal(self):
        current, previous, unrelated = self.retirement_stages()
        other_residue = unrelated.with_name(f'.prune-{unrelated.name}-1234')
        other_residue.mkdir()
        residue = previous.with_name(f'.prune-{previous.name}-1234')
        previous.rename(residue)
        result = self.run_retire(current, previous)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(residue.name, result.stdout)
        self.assertNotIn(other_residue.name, result.stdout)
        self.assertTrue(residue.is_dir())
        self.assertTrue(other_residue.is_dir())
        self.assertTrue(current.is_dir())
        self.assertTrue(unrelated.is_dir())

        residue.rename(previous)
        shutil.rmtree(previous)
        retry = self.run_retire(current, previous)
        self.assertEqual(retry.returncode, 0, retry.stdout)
        self.assertTrue(other_residue.is_dir())

    def test_retire_preserves_locally_changed_exports(self):
        current, previous, unrelated = self.retirement_stages()
        receipt = previous / 'pkgsrc-export.json'
        local_file = previous / 'pkgsrc/net/libfetch/local.txt'
        local_file.write_text('Local change\n')
        later = receipt.stat().st_mtime_ns + 2_000_000_000
        os.utime(local_file, ns=(later, later))

        result = self.run_retire(current, previous)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('changed after export', result.stdout)
        self.assertEqual(local_file.read_text(), 'Local change\n')
        self.assertTrue(current.is_dir())
        self.assertTrue(unrelated.is_dir())

    def test_collects_independent_roles_in_parallel_and_preserves_lock_order(self):
        result = self.run_build()
        self.assertEqual(result.returncode, 97, result.stdout)
        databases = json.loads((self.state / 'observed-databases.json').read_text())
        self.assertCountEqual(databases, [str(self.native_db), str(self.target_db)])
        counters = json.loads(self.counter.read_text())
        self.assertEqual(counters['maximum'], 2, counters)
        self.assertEqual(len(counters['finished']), len(self.nodes), counters)
        locks = [line.split('\t') for line in (self.root / 'locks.tsv').read_text().splitlines()]
        self.assertEqual([Path(work).name for _, work, _, _ in locks],
                         ['native', 'target', 'target', 'target'])
        self.assertEqual([work for _, work, _, _ in locks], [
            str(self.work / 'tools_echo' / 'native'), str(self.work / 'text_alpha' / 'target'),
            str(self.work / 'text_beta' / 'target'), str(self.work / 'text_gamma' / 'target')])
        finished = counters['finished']
        self.assertIn('tools/echo:native:crossfed', finished)
        self.assertIn('text/beta:target:plain', finished)
        self.assertIn('text/alpha:target:plain', finished)

    def test_reuse_lock_plan_checks_inputs_and_keeps_supervision(self):
        def prepare():
            result = self.run_build(extra_env={'CROSS_BULK_VARS_CACHE': 'yes',
                                               'TEST_SLOW_QUERY_DELAY': '.01'})
            self.assertEqual(result.returncode, 97, result.stdout)
            return (self.root / 'locks.tsv').read_bytes(), result.stdout

        rows, _ = prepare()
        plan = self.state / 'lock-plan'
        self.assertEqual((plan / 'rows').read_bytes(), rows)
        (self.root / 'locks.tsv').unlink()
        # The plan must work without re-reading a separate cache for each node.
        shutil.rmtree(self.state / 'vars')
        second, message = prepare()
        self.assertEqual(rows, second)
        self.assertIn('Reused stage lock plan', message)
        self.assertEqual(len(json.loads(self.counter.read_text())['started']), len(self.nodes))
        (plan / 'rows').write_bytes(rows.splitlines(keepends=True)[0])
        restored, message = prepare()
        self.assertNotIn('Reused stage lock plan', message)
        self.assertEqual(rows, restored)
        (self.pkgsrc / 'text/beta/Makefile').write_text('# changed input\n')
        self.assertNotIn('Reused stage lock plan', prepare()[1])
        (self.state / 'edges').write_text('')
        self.assertNotIn('Reused stage lock plan', prepare()[1])
        (self.state / 'order').write_text('text/beta\ntext/alpha\n')
        changed, message = prepare()
        self.assertNotIn('Reused stage lock plan', message)
        self.assertEqual(len(changed.splitlines()), 2)

    def test_retry_only_the_reader_of_a_replaced_option_file(self):
        env = {'CROSS_BULK_VARS_CACHE': 'yes', 'CROSS_BULK_JOBS': '1',
               'TEST_SLOW_QUERY_DELAY': '.01', 'TEST_REPLACE_OPTION': 'yes'}
        first = self.run_build(extra_env=env)
        self.assertEqual(first.returncode, 97, first.stdout)
        queries = json.loads(self.counter.read_text())['started']
        self.assertEqual(queries, ['tools/echo', 'text/alpha', 'text/beta', 'text/gamma', 'text/alpha'])
        self.assertIn('Reused stage lock plan', self.run_build(extra_env=env).stdout)
        provider = self.target_db / 'shared-1.0'
        provider.mkdir(parents=True)
        (provider / '+BUILD_INFO').write_text('PKG_OPTIONS=large\n')
        self.assertNotIn('Reused stage lock plan', self.run_build(extra_env=env).stdout)

    def test_changed_work_directory_never_reaches_the_supervisor(self):
        result = self.run_build(extra_env={
            'CROSS_BULK_VARS_CACHE': 'yes', 'CROSS_BULK_JOBS': '1',
            'TEST_SLOW_QUERY_DELAY': '.01', 'TEST_REPLACE_OPTION': 'yes', 'TEST_MOVE_WORK': 'yes'})
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('Stage work directories changed', result.stdout)
        self.assertFalse((self.root / 'locks.tsv').exists())
        self.assertFalse((self.state / 'lock-plan').exists())

    def test_native_graph_does_not_lease_the_target_database(self):
        native = 'tools/echo@native'
        (self.state / 'order').write_text(native + '\n')
        (self.state / 'edges').write_text(f'{native} {native}\n')
        result = self.run_build()
        self.assertEqual(result.returncode, 97, result.stdout)
        databases = json.loads((self.state / 'observed-databases.json').read_text())
        self.assertEqual(databases, [str(self.native_db)])

    def test_native_package_with_target_settings_leases_both_databases(self):
        result = self.run_build(package='tools/echo@native')
        self.assertEqual(result.returncode, 97, result.stdout)
        databases = json.loads((self.state / 'observed-databases.json').read_text())
        self.assertCountEqual(databases, [str(self.native_db), str(self.target_db)])

    def test_query_failure_drains_workers_and_never_supervises_partial_rows(self):
        result = self.run_build(fail_path='text/alpha')
        self.assertNotEqual(result.returncode, 97, result.stdout)
        counters = json.loads(self.counter.read_text())
        self.assertEqual(counters['running'], 0, counters)
        self.assertGreaterEqual(len(counters['started']), 2, counters)
        self.assertGreater(counters.get('running_when_failed', 0), 1, counters)
        self.assertEqual(len(counters['finished']), len(counters['started']), counters)
        self.assertFalse((self.root / 'locks.tsv').exists(), result.stdout)
        self.assertFalse((self.state / 'build.lock').exists(), result.stdout)

    def test_balances_expensive_tail_queries_and_preserves_lock_order(self):
        result = self.run_build()
        self.assertEqual(result.returncode, 97, result.stdout)
        counters = json.loads(self.counter.read_text())
        slow = [row for row in counters['timings'] if row['path'] in ('text/beta', 'text/gamma')]
        self.assertEqual(len(slow), 2, counters)
        self.assertLess(max(row['start'] for row in slow), min(row['end'] for row in slow), counters)
        locks = [line.split('\t') for line in (self.root / 'locks.tsv').read_text().splitlines()]
        self.assertEqual([Path(work).name for _, work, _, _ in locks],
                         ['native', 'target', 'target', 'target'])


if __name__ == '__main__':
    unittest.main()
