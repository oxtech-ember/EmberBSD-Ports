#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD; AI-assisted adapter regressions.
"""Subprocess checks for the native pkgsrc metadata adapter."""
import json
import hashlib
import importlib.util
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'export-build-graph.py'
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location('export_build_graph', SCRIPT)
graph = importlib.util.module_from_spec(spec)
spec.loader.exec_module(graph)


class ClangProbeTests(unittest.TestCase):
    def test_selected_binding_and_compiler_replacement(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            commands = root / 'commands'
            commands.mkdir()
            (root / 'bin').mkdir()
            driver = root / 'bin/clang'
            bound = commands / 'cc'
            bound.touch()
            driver.symlink_to(bound)
            program = root / 'clang'
            program.write_text('first binary')
            manifest = commands / 'commands.json'
            manifest.write_text(json.dumps({'format': 'emberbsd-compiler-binding',
                                            'commands': {'cc': [str(program)]}}))
            selected = graph.BoundClang.from_manifest(manifest)
            self.assertEqual(selected.driver, str(driver))
            selected.check()
            program.write_text('other binary')
            os.utime(program, ns=(1_000_000_000, 1_000_000_000))
            with self.assertRaisesRegex(graph.ExportError, 'compiler changed'):
                selected.check()
            selected = graph.BoundClang.from_manifest(manifest)
            replacement = root / 'updated'
            replacement.write_text('other binary')
            replacement.replace(program)
            with self.assertRaisesRegex(graph.ExportError, 'compiler changed'):
                selected.check()
            driver.unlink()
            driver.symlink_to(program)
            self.assertIsNone(graph.BoundClang.from_manifest(manifest))


class ExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sdk_source = os.environ['EMBERBSD_SDK_SOURCE']

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.pkgsrc = self.path / 'pkgsrc'
        self.pkgsrc.mkdir()
        (self.pkgsrc / 'shared.mk').write_text('SHARED=yes\n')
        self.packages = {
            'devel/app': {'TOOL_DEPENDS': 'generator>=2:../../devel/generator',
                          'BUILD_DEPENDS': 'library>=1:../../devel/library',
                          'DEPENDS': 'runtime>=1:../../devel/runtime',
                          'TEST_DEPENDS': 'tests>=1:../../devel/tests',
                          'BOOTSTRAP_DEPENDS': 'bootstrap>=1:../../devel/bootstrap'},
            'devel/generator': {'PKGVERSION': '2', 'BUILD_DEPENDS': 'hostlib>=1:../../devel/hostlib'},
            'devel/library': {}, 'devel/runtime': {}, 'devel/tests': {},
            'devel/bootstrap': {}, 'devel/hostlib': {},
        }
        for package in self.packages:
            directory = self.pkgsrc / package
            directory.mkdir(parents=True)
            (directory / 'Makefile').write_text('# Native metadata fixture\n')
            (directory / 'patches').mkdir()
            (directory / 'patches' / 'patch-one').write_text('patch bytes\n')
        installer = self.pkgsrc / 'pkgtools/pkg_install'
        installer.mkdir(parents=True)
        (installer / 'Makefile').write_text('# Native tool selection fixture\n')
        self.config = self.path / 'mk.conf'
        self.config.write_text('# Prepared cross configuration\n')
        self.toolchain = self.path / 'toolchain.json'
        self.toolchain.write_text('{"compiler":"GCC16","revision":"fixture"}\n')
        self.base = self.path / 'base.json'
        self.base.write_text('{"target":"aarch64","revision":"fixture"}\n')
        self.bmake = self.path / 'bmake'
        self.bmake.write_text('#!' + sys.executable + '\n' + r'''
import json, os, pathlib, sys
args = sys.argv[1:]
directory = pathlib.Path(args[args.index('-C') + 1])
root = directory.parents[1]
settings = dict(arg.split('=', 1) for arg in args if '=' in arg and not arg.startswith('${'))
tracked = settings.get('TEST_PARALLEL') == 'yes'
package = directory.relative_to(root).as_posix()
if 'show-var' in args and 'show-vars' not in args:
    varname = settings['VARNAME']
    with (root / 'calls.jsonl').open('a') as stream:
        stream.write(json.dumps({'package': package, 'settings': settings,
                                 'targets': ['show-var'], 'variable': varname,
                                 'verified_env': os.environ.get('EMBERBSD_NATIVE_TOOLSET_VERIFIED'),
                                 'clang_driver': os.environ.get('_EMBER_GRAPH_CLANG_DRIVER'),
                                 'clang_version': os.environ.get('_EMBER_GRAPH_CLANG_VERSION'),
                                 'ccpath': os.environ.get('CCPATH')}) + '\n')
    if package == 'pkgtools/pkg_install':
        host_path = root / 'host-current.json'
        if not host_path.exists():
            if varname == 'EMBERBSD_NATIVE_TOOLSET_VERIFIED':
                print('')
                sys.exit(0)
            print('host selection fixture is absent', file=sys.stderr)
            sys.exit(2)
        host = json.loads(host_path.read_text())
        verified = host['verified']
        if varname == 'EMBERBSD_NATIVE_TOOLSET_VERIFIED':
            count_path = root / 'native-verifier-count'
            if os.environ.get('EMBERBSD_NATIVE_TOOLSET_VERIFIED') != verified:
                count = int(count_path.read_text()) if count_path.exists() else 0
                count_path.write_text(str(count + 1))
            print(verified)
            sys.exit(0)
        if os.environ.get('EMBERBSD_NATIVE_TOOLSET_VERIFIED') != verified:
            print('native toolset was not verified', file=sys.stderr)
            sys.exit(3)
        if varname in ('PKG_INFO', '_HOST_PKG_DBDIR') and settings.get('USE_CROSS_COMPILE') != 'no':
            print('host database query must be native', file=sys.stderr)
            sys.exit(5)
        if varname == '_PKG_DBDIR' and 'USE_CROSS_COMPILE' in settings:
            print('target database query must follow the cross pkgdb snapshot', file=sys.stderr)
            sys.exit(6)
        print(host['vars'][varname])
        sys.exit(0)
    values = json.loads((root / 'metadata.json').read_text())[package]
    assert varname != 'PKGBASE', 'query PKGBASE with the selected package metadata'
    print(values.get(varname, ''))
    sys.exit(0)
host_path = root / 'host-current.json'
verified_env = os.environ.get('EMBERBSD_NATIVE_TOOLSET_VERIFIED')
verified_value = json.loads(host_path.read_text())['verified'] if host_path.exists() else ''
if host_path.exists() and verified_env not in (None, verified_value):
    print('metadata query received a stale native toolset', file=sys.stderr)
    sys.exit(9)
if tracked:
    events = root / 'events'
    events.mkdir(exist_ok=True)
    pid = str(__import__('os').getpid())
    (events / (pid + '.query.json')).write_text(json.dumps({
        'package': package, 'cross': settings['USE_CROSS_COMPILE'],
        'pattern': settings.get('PKGNAME_REQD')}))
    (events / (pid + '.start')).write_text(str(__import__('time').monotonic_ns()))
    __import__('time').sleep(0.05)
values = json.loads((root / 'metadata.json').read_text())[package]
values = dict(values)
if settings.get('USE_CROSS_COMPILE') == 'yes':
    version_file = root / 'clang-version'
    version = version_file.read_text().strip() if version_file.exists() else '23.1.8'
    # clang.mk reports a probe only when it actually runs the selected driver.
    values['CCPATH'] = os.environ.get('_EMBER_GRAPH_CLANG_DRIVER', '')
    values['CLANG_VERSION'] = os.environ.get('_EMBER_GRAPH_CLANG_VERSION', version)
    if '_EMBER_GRAPH_CLANG_VERSION' not in os.environ:
        values['_EMBER_GRAPH_CLANG_OBSERVED'] = version
path_options = values.pop('_options_by_path_and_required', {})
if path_options:
    selected = path_options.get(__import__('os').environ['PATH'], {})
    values['PKG_OPTIONS'] = selected.get(settings.get('PKGNAME_REQD'), 'regular')
options = values.pop('_options_by_required', {})
if options:
    values['PKG_OPTIONS'] = options.get(settings.get('PKGNAME_REQD'), 'default')
cross = settings['USE_CROSS_COMPILE']
if values.pop('_darwin_sdk_guard', None) and cross == 'no' and 'EMBERBSD_DARWIN_SDK_VERSION' not in settings:
    values['PKG_FAIL_REASON'] = '"compiler-rt Darwin requires explicit OSX_SDK_PATH and EMBERBSD_DARWIN_SDK_VERSION"'
version = values.get('PKGVERSION', '1')
values.setdefault('PKGBASE', directory.name)
values.setdefault('PKGNAME', directory.name + '-' + version)
values.setdefault('PKGVERSION', version)
values.setdefault('USE_CROSS_COMPILE', cross)
values.setdefault('MACHINE_ARCH', 'aarch64' if cross == 'yes' else 'x86_64')
values.setdefault('MACHINE_GNU_PLATFORM', 'aarch64--netbsd' if cross == 'yes' else 'x86_64--linux')
values.setdefault('.MAKE.MAKEFILES', 'Makefile ../../shared.mk')
values.setdefault('PATCHDIR', 'patches')
values.setdefault('_PATH_ORIG', __import__('os').environ['PATH'])
values.setdefault('PKGSRC_MAKE_ENV', 'MAKECONF=' + settings['MAKECONF'])
values.setdefault('CROSSTARGETSETTINGS', 'TARGET_OPSYS=NetBSD TARGET_MACHINE_ARCH=aarch64')
values.setdefault('EMBERBSD_NATIVE_TOOLSET_VERIFIED', verified_value)
if host_path.exists() and verified_env != verified_value:
    count_path = root / 'native-verifier-count'
    count = int(count_path.read_text()) if count_path.exists() else 0
    count_path.write_text(str(count + 1))
with (root / 'calls.jsonl').open('a') as stream:
    stream.write(json.dumps({'package': package, 'settings': settings,
                                 'targets': [arg for arg in args if arg == 'show-vars'],
                                 'verified_env': verified_env,
                                 'clang_driver': os.environ.get('_EMBER_GRAPH_CLANG_DRIVER'),
                                 'clang_version': os.environ.get('_EMBER_GRAPH_CLANG_VERSION'),
                                 'ccpath': os.environ.get('CCPATH')}) + '\n')
if '-dg1' in args:
    print('#*** Global Variables:', file=sys.stderr)
    for name in sorted(values):
        if name.startswith('FILESDIR.'):
            print(name + ' = ' + values[name], file=sys.stderr)
    print('#*** Command-line Variables:', file=sys.stderr)
    if values.get('_inventory_error'):
        print('PRIVATE_VALUE = ' + values['_inventory_error'], file=sys.stderr)
        if tracked:
            (events / (str(__import__('os').getpid()) + '.end')).write_text(str(__import__('time').monotonic_ns()))
        sys.exit(2)
for index, arg in enumerate(args):
    if arg == '-V':
        print(values.get(args[index + 1][2:-1], ''))
if tracked:
    (events / (str(__import__('os').getpid()) + '.end')).write_text(str(__import__('time').monotonic_ns()))
''')
        self.bmake.chmod(0o755)
        self.pkg_admin = self.path / 'pkg_admin'
        self.pkg_admin.write_text('#!' + sys.executable + '\n' + r'''
import sys
assert sys.argv[1] == 'pmatch'
pattern, name = sys.argv[2:]
# Deliberately narrow fixture matcher; production invokes pkg_admin itself.
if '>=' not in pattern:
    sys.exit(0 if pattern == name else 1)
expected, minimum = pattern.split('>=')
actual, version = name.rsplit('-', 1)
sys.exit(0 if actual == expected and int(version) >= int(minimum) else 1)
''')
        self.pkg_admin.chmod(0o755)
        self.counter = 0

    def test_native_toolset_key_is_a_single_token(self):
        key = '/sdk|/host|clang|fetch|/host-tools.mk|||abi-a45b0d45b2af338bb2af338bb2af338b'
        self.assertEqual(graph.verified_native_toolset(key, 'bmake metadata'), key)
        with self.assertRaisesRegex(graph.ExportError, 'invalid EMBERBSD_NATIVE_TOOLSET_VERIFIED'):
            graph.verified_native_toolset(key + ' /bad', 'bmake metadata')

    def run_export(self, *extra, success=True, inventory=True, environment=None):
        (self.pkgsrc / 'metadata.json').write_text(json.dumps(self.packages))
        self.counter += 1
        output = self.path / ('graph-' + str(self.counter) + '.json')
        requirements = self.path / ('test-requirements-' + str(self.counter) + '.json')
        if '--dependency-phase' in extra and 'build' in extra and inventory:
            extra += ('--test-requirements-output', str(requirements))
        command = [sys.executable, str(SCRIPT), '--sdk-source', self.sdk_source, '--pkgsrc', str(self.pkgsrc),
                   '--makeconf', str(self.config), '--bmake', str(self.bmake),
                   '--pkg-admin', str(self.pkg_admin), '--target', 'aarch64',
                   '--triplet', 'aarch64--netbsd', '--revision', 'fixture',
                   '--toolchain-input', str(self.toolchain), '--base-input', str(self.base),
                   '--root', 'devel/app', '--output', str(output), *extra]
        process_environment = dict(os.environ)
        process_environment.update(environment or {})
        result = subprocess.run(command, capture_output=True, text=True, env=process_environment)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.last_inventory = json.loads(requirements.read_text()) if requirements.exists() else None
            if self.last_inventory:
                self.assertEqual(self.last_inventory['graph_sha256'], hashlib.sha256(output.read_bytes()).hexdigest())
            return json.loads(output.read_text())
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(output.exists())
        self.assertFalse(requirements.exists())
        return result.stderr

    def nodes(self, graph):
        return {node['id']: node for node in graph['nodes']}

    def test_runtime_phase_does_not_query_build_only_packages(self):
        # Missing build-tool recipes must not prevent a binary catalog export.
        for package in ('devel/generator', 'devel/library', 'devel/tests', 'devel/bootstrap'):
            self.packages[package]['PKG_FAIL_REASON'] = 'not available on publisher'
        nodes = self.nodes(self.run_export('--dependency-phase', 'runtime'))
        self.assertEqual(set(nodes), {'target:devel/app', 'target:devel/runtime'})
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        self.assertEqual({call['package'] for call in calls}, {'devel/app', 'devel/runtime'})
        self.assertIsNone(self.last_inventory)

    def test_plain_pkgsrc_does_not_inject_a_native_toolset_key(self):
        self.run_export()
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        metadata = [call for call in calls if 'show-vars' in call.get('targets', [])]
        self.assertTrue(metadata)
        self.assertTrue(all(call['verified_env'] is None for call in metadata))
        self.assertFalse((self.pkgsrc / 'native-verifier-count').exists())

    def test_input_hash_queries_do_not_see_the_compiler_cache(self):
        # The cross profile adds ccache to a build, not to a package's inputs.
        self.run_export()
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        metadata = [call for call in calls if 'show-vars' in call.get('targets', [])]
        self.assertTrue(metadata)
        self.assertTrue(all(call['settings'].get('EMBERBSD_KEY_QUERY') == 'yes' for call in metadata))
        with self.assertRaises(graph.ExportError):
            graph.make_variables(['EMBERBSD_KEY_QUERY=no'])

    def test_clang_probe_is_seeded_once_for_target_and_never_native(self):
        compiler = self.path / 'compiler'
        commands = compiler / 'commands'
        binary = compiler / 'clang'
        driver = compiler / 'bin/clang'
        commands.mkdir(parents=True)
        driver.parent.mkdir()
        binary.write_text('selected clang\n')
        driver.symlink_to(binary)
        (commands / 'cc').symlink_to(binary)
        (commands / 'commands.json').write_text(json.dumps({
            'format': 'emberbsd-compiler-binding',
            'commands': {'cc': [str(binary)]}}))
        self.toolchain = commands / 'commands.json'

        self.packages['devel/app']['_PATH_ORIG'] = '/sdk/child/bin'
        # The first child query probes Clang. Another parent requests the same
        # child with a different minimum version and a seeded compiler version.
        self.packages['devel/library']['PKGVERSION'] = '2'
        self.packages['devel/runtime']['BUILD_DEPENDS'] = 'library>=2:../../devel/library'
        first_graph = self.run_export('--jobs', '1', environment={
            'CCPATH': 'ambient-ccpath',
            '_EMBER_GRAPH_CLANG_DRIVER': 'ambient-driver',
            '_EMBER_GRAPH_CLANG_VERSION': 'ambient-version'})
        calls = [json.loads(line) for line in
                 (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        target = [call for call in calls
                  if call['settings'].get('USE_CROSS_COMPILE') == 'yes' and
                  'show-vars' in call['targets']]
        native = [call for call in calls
                  if call['settings'].get('USE_CROSS_COMPILE') == 'no' and
                  'show-vars' in call['targets']]
        self.assertGreaterEqual(len(target), 2)
        self.assertEqual(target[0]['clang_driver'], str(driver))
        self.assertIsNone(target[0]['clang_version'])
        self.assertTrue(any(call['clang_version'] == '23.1.8' for call in target[1:]))
        self.assertTrue(all(call['clang_driver'] is None for call in native))
        self.assertTrue(all(call['clang_version'] is None for call in native))
        self.assertTrue(all(call['verified_env'] is None for call in native))
        self.assertTrue(all(call['ccpath'] is None for call in calls))
        self.assertIn('compiler-versions', first_graph['context']['shared_inputs'])
        (self.pkgsrc / 'clang-version').write_text('24.1.0\n')
        changed_version = self.run_export()
        self.assertNotEqual(first_graph['context']['shared_inputs']['compiler-versions'],
                            changed_version['context']['shared_inputs']['compiler-versions'])

    def test_verified_native_key_is_reused_and_ambient_value_is_ignored(self):
        self.enable_host_db(['generator-2'])
        graph = self.run_export('--jobs', '3', environment={
            'EMBERBSD_NATIVE_TOOLSET_VERIFIED': 'untrusted-value'})
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        metadata = [call for call in calls if 'show-vars' in call.get('targets', [])]
        self.assertEqual({call['verified_env'] for call in metadata}, {None, 'verified-native'})
        self.assertEqual(sum(call['verified_env'] is None for call in metadata), 1)
        self.assertEqual((self.pkgsrc / 'native-verifier-count').read_text(), '1')
        self.assertNotIn('untrusted-value', json.dumps(calls))
        self.assertEqual({node.split('@', 1)[0] for node in self.nodes(graph)}, {
            'target:devel/app', 'target:devel/library', 'target:devel/runtime',
            'target:devel/tests', 'host:devel/bootstrap', 'host:devel/generator',
            'host:devel/hostlib'})

    def test_host_generator_reads_a_target_build_dependency(self):
        self.packages['devel/generator']['EMBERBSD_TARGET_BUILD_DEPENDS'] = 'library>=1:../../devel/library'
        nodes = self.nodes(self.run_export('--dependency-phase', 'build'))
        generator = next(key for key in nodes if key.startswith('host:devel/generator@'))
        self.assertIn({'id': 'target:devel/library', 'kind': 'build', 'patterns': ['library>=1']},
                      nodes[generator]['dependencies'])
        self.assertNotIn('host:devel/library', nodes)

    def test_cross_roles_follow_native_installer(self):
        graph = self.run_export()
        self.assertNotIn('host-pkg-info-argv', graph['context']['shared_inputs'])
        nodes = self.nodes(graph)
        generator = next(key for key in nodes if key.startswith('host:devel/generator@'))
        bootstrap = next(key for key in nodes if key.startswith('host:devel/bootstrap@'))
        self.assertEqual(nodes['target:devel/app']['dependencies'], [
            {'id': bootstrap, 'kind': 'tool', 'patterns': ['bootstrap>=1']},
            {'id': generator, 'kind': 'tool', 'patterns': ['generator>=2']},
            {'id': 'target:devel/library', 'kind': 'build', 'patterns': ['library>=1']},
            {'id': 'target:devel/runtime', 'kind': 'runtime', 'patterns': ['runtime>=1']},
            {'id': 'target:devel/tests', 'kind': 'test', 'patterns': ['tests>=1']}])
        self.assertEqual(nodes[generator]['dependencies'],
                         [{'id': 'host:devel/hostlib', 'kind': 'build', 'patterns': ['hostlib>=1']}])
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        calls = {call['package']: call['settings'] for call in calls}
        self.assertEqual(calls['devel/generator']['USE_CROSS_COMPILE'], 'no')
        self.assertEqual(calls['devel/generator']['TARGET_MACHINE_ARCH'], 'aarch64')
        self.assertNotIn('TARGET_MACHINE_ARCH', calls['devel/hostlib'])
        self.assertEqual(calls['devel/tests']['USE_CROSS_COMPILE'], 'yes')
        self.assertNotIn(str(self.path), json.dumps(graph))

    def test_parallel_jobs_preserve_graph_and_bound_bmake_concurrency(self):
        common = ('--make-variable', 'TEST_PARALLEL=yes')
        serial = self.run_export(*common, '--jobs', '1')
        parallel = self.run_export(*common, '--jobs', '2')
        self.assertEqual(serial, parallel)
        events = self.pkgsrc / 'events'
        intervals = []
        for start in events.glob('*.start'):
            end = events / (start.name[:-6] + '.end')
            self.assertTrue(end.is_file(), f'query process did not finish: {start.name}')
            intervals.extend(((int(start.read_text()), 1), (int(end.read_text()), -1)))
        active = peak = 0
        for _, delta in sorted(intervals):
            active += delta
            peak = max(peak, active)
        self.assertEqual(peak, 2)
        serial = self.run_export(*common, '--dependency-phase', 'build')
        serial_inventory = self.last_inventory
        parallel = self.run_export(*common, '--jobs', '2', '--dependency-phase', 'build')
        self.assertEqual(serial, parallel)
        self.assertEqual(serial_inventory, self.last_inventory)

    def test_default_jobs_use_available_cpus_and_unavailable_jobserver_stays_serial(self):
        sys.path.insert(0, str(Path(self.sdk_source) / 'src'))
        from emberbsd_sdk import jobserver
        from emberbsd_sdk.cpu_capacity import available_cpu_count

        common = ('--make-variable', 'TEST_PARALLEL=yes')
        graph = self.run_export(*common, environment={'MAKEFLAGS': ''})
        events = self.pkgsrc / 'events'

        def peak_concurrency():
            intervals = []
            for start in events.glob('*.start'):
                end = events / (start.name[:-6] + '.end')
                self.assertTrue(end.is_file(), f'query process did not finish: {start.name}')
                intervals.extend(((int(start.read_text()), 1), (int(end.read_text()), -1)))
            active = peak = 0
            for _, delta in sorted(intervals):
                active += delta
                peak = max(peak, active)
            return peak

        if available_cpu_count() > 1:
            self.assertGreater(peak_concurrency(), 1)

        for event in events.iterdir():
            event.unlink()
        parallel = self.run_export(*common, '--jobs', '4', environment={
            'MAKEFLAGS': '-j8 --jobserver-auth=99,100'})
        self.assertEqual(graph, parallel)
        self.assertEqual(peak_concurrency(), 1)

        for event in events.iterdir():
            event.unlink()
        fifo = self.path / 'parent-jobserver'
        with jobserver.serve(fifo, 4) as makeflags:
            descriptor = os.open(fifo, os.O_RDWR | os.O_NONBLOCK)
            held = os.read(descriptor, 2)
            try:
                parallel = self.run_export(*common, '--jobs', '4', environment={
                    'MAKEFLAGS': makeflags})
            finally:
                os.write(descriptor, held)
                os.close(descriptor)
        self.assertEqual(graph, parallel)
        self.assertEqual(peak_concurrency(), 2)

    def test_parallel_metadata_failures_retry_only_the_affected_query(self):
        failures = (subprocess.TimeoutExpired('bmake', 1), graph.InventoryQueryError('inventory failed'))
        for error in failures:
            with self.subTest(error=type(error).__name__):
                args = types.SimpleNamespace(pkgsrc=self.pkgsrc, makeconf=self.config, bmake=self.bmake,
                                             pkg_admin=self.pkg_admin, make_variable=[], max_nodes=10, jobs=2,
                                             mode='cross', toolchain_input=self.toolchain)
                exporter = graph.Exporter(args, lambda path: '')
                exporter.native_toolset_initialized = True
                calls = []

                def query(package, *_):
                    calls.append(package)
                    if package == 'devel/library' and calls.count(package) == 1:
                        raise error
                    return {'_VERIFIED_NATIVE_TOOLSET': None, 'PKGNAME': package}

                exporter.query = query
                requests = [(name, 'yes', {}, {}, '') for name in ('devel/app', 'devel/library', 'devel/runtime')]
                exporter.prefetch(requests)
                self.assertCountEqual(calls, ['devel/app', 'devel/library', 'devel/runtime', 'devel/library'])
                self.assertEqual(calls[-1], 'devel/library')
                self.assertEqual(len(exporter.query_results), 3)

    def test_head_verification_requires_both_tools_and_a_shared_receipt(self):
        for option in ('--git', '--export-patch'):
            with self.subTest(option=option):
                self.assertIn('supply both', self.run_export(option, sys.executable, success=False))
        error = self.run_export('--git', sys.executable, '--export-patch', sys.executable, success=False)
        self.assertIn('requires a shared pkgsrc export receipt', error)

    def test_shared_export_binds_the_recorded_revision_and_inputs(self):
        snapshot = {'api': 1, 'files': {}, 'trees': {}, 'upstream': '1' * 40}
        checksum = hashlib.sha256(json.dumps(snapshot, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        patch = {'path': '/fixture/patch', 'sha256': '2' * 64}
        revision = '3' * 40
        receipt = dict(format='emberbsd-pkgsrc-shared-export', version=5, material={'net/libfetch/files': {}},
                       inputs=snapshot, identity=dict(api=1, ports_commit=revision, upstream='1' * 40,
                                                      patch=patch, export_inputs_sha256=checksum))
        (self.pkgsrc.parent / 'pkgsrc-export.json').write_text(json.dumps(receipt))
        self.assertIn('revision differs', self.run_export(success=False))
        value = self.run_export('--revision', revision)
        self.assertNotIn('pkgsrc-export', value['context']['shared_inputs'])
        self.assertNotIn(checksum, json.dumps(value))

    def test_parallel_frontier_coalesces_exact_requests(self):
        self.packages['devel/app']['DEPENDS'] = 'library>=1:../../devel/library'
        self.run_export('--jobs', '3')
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        self.assertEqual(sum(call['package'] == 'devel/library' for call in calls), 1)

    def test_metadata_queries_use_pkgsrc_show_vars_target(self):
        self.packages['devel/app']['FILESDIR.extra'] = 'patches'
        self.run_export()
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        app_calls = [call for call in calls if call['package'] == 'devel/app']
        self.assertEqual(len(app_calls), 2)
        self.assertTrue(all(call['targets'] == ['show-vars'] for call in app_calls))

    def test_parallel_frontier_prefetches_new_patterns_for_known_nodes(self):
        self.packages['devel/app']['BUILD_DEPENDS'] = (
            'library>=1:../../devel/library runtime>=1:../../devel/runtime')
        self.packages['devel/runtime']['BUILD_DEPENDS'] = 'library>=2:../../devel/library'
        self.packages['devel/library']['BUILD_DEPENDS'] = 'hostlib>=1:../../devel/hostlib'
        self.packages['devel/library']['PKGVERSION'] = '2'
        options = ('--make-variable', 'TEST_PARALLEL=yes')
        serial = self.run_export('--jobs', '1', *options)
        events = self.pkgsrc / 'events'
        for event in events.iterdir():
            event.unlink()
        parallel = self.run_export('--jobs', '4', *options)
        self.assertEqual(serial, parallel)

        intervals = {}
        for metadata in events.glob('*.query.json'):
            query = json.loads(metadata.read_text())
            if query['cross'] != 'yes':
                continue
            pid = metadata.name[:-len('.query.json')]
            start = int((events / (pid + '.start')).read_text())
            end = int((events / (pid + '.end')).read_text())
            intervals[(query['package'], query['pattern'])] = (start, end)
        variant = intervals[('devel/library', 'library>=2')]
        new_node = intervals[('devel/hostlib', 'hostlib>=1')]
        self.assertLess(max(variant[0], new_node[0]), min(variant[1], new_node[1]))

    def test_parallel_frontier_does_not_prefetch_past_node_limit(self):
        self.run_export('--jobs', '10', '--max-nodes', '1', success=False)
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        self.assertEqual([call['package'] for call in calls], ['devel/app'])

    def test_parallel_frontier_finishes_running_queries_after_failure(self):
        self.packages['devel/library']['_inventory_error'] = 'provider unavailable'
        self.run_export('--jobs', '2', '--make-variable', 'TEST_PARALLEL=yes', success=False)
        events = self.pkgsrc / 'events'
        starts = list(events.glob('*.start'))
        self.assertTrue(starts)
        self.assertTrue(all((events / (start.name[:-6] + '.end')).is_file() for start in starts))

    def test_target_rechecks_inherited_paths_and_binds_both(self):
        self.packages['devel/app'] = {
            'DEPENDS': 'library>=1:../../devel/library runtime>=1:../../devel/runtime',
            '_PATH_ORIG': '/sdk/first/bin',
        }
        self.packages['devel/runtime'] = {
            'DEPENDS': 'library>=1:../../devel/library', '_PATH_ORIG': '/sdk/second/bin',
        }
        self.packages['devel/library']['_PATH_ORIG'] = '/sdk/selected/bin'
        def library(jobs):
            graph = self.run_export('--jobs', str(jobs))
            return self.nodes(graph)['target:devel/library']['input_sha256']
        before = library(1)
        self.assertEqual(before, library(2))
        self.packages['devel/runtime']['_PATH_ORIG'] = '/sdk/third/bin'
        self.assertNotEqual(before, library(2))
        del self.packages['devel/library']['_PATH_ORIG']
        for jobs in ('1', '2'):
            self.assertIn('conflicting package variants', self.run_export('--jobs', jobs, success=False))

    def test_repeated_pattern_must_match_in_each_parent_path(self):
        self.packages['devel/app'] = {
            'DEPENDS': 'library>=1:../../devel/library runtime>=1:../../devel/runtime',
            '_PATH_ORIG': '/sdk/first/bin',
        }
        self.packages['devel/runtime'] = {
            'DEPENDS': 'library-1:../../devel/library tests>=1:../../devel/tests',
            '_PATH_ORIG': '/sdk/second/bin',
        }
        self.packages['devel/tests'] = {
            'DEPENDS': 'library-1:../../devel/library', '_PATH_ORIG': '/sdk/first/bin',
        }
        self.packages['devel/library'] = {
            '_PATH_ORIG': '/sdk/child/bin',
            '_options_by_path_and_required': {'/sdk/first/bin': {'library-1': 'other'}},
        }
        for jobs in ('1', '2'):
            self.assertIn('conflicting package variants', self.run_export('--jobs', jobs, success=False))

    def test_parallel_frontier_preserves_context_and_variant_refusals(self):
        self.packages['devel/app']['PKGSRC_MAKE_ENV'] = 'CFLAGS=-O0'
        self.assertIn('conflicting recursive contexts', self.run_export(
            '--jobs', '2', '--root', 'devel/library', success=False))
        self.packages['devel/app'].pop('PKGSRC_MAKE_ENV')
        self.packages['devel/tests']['DEPENDS'] = 'library>=0:../../devel/library'
        self.packages['devel/library']['_options_by_required'] = {
            'library>=0': 'debug', 'library>=1': 'normal'}
        self.assertIn('conflicting package variants', self.run_export('--jobs', '2', success=False))

    def test_native_context_stays_host(self):
        graph = self.run_export('--mode', 'native', '--target', 'x86_64', '--triplet', 'x86_64--linux')
        self.assertTrue(all(node['id'].startswith('host:') for node in graph['nodes']))

    def test_explicit_make_variables_reach_every_query_and_are_recorded(self):
        graph = self.run_export('--make-variable', 'EMBERBSD_DARWIN_BOOTSTRAP=yes',
                                '--make-variable', 'EMBERBSD_DARWIN_TOOL_PHASE=initial',
                                '--make-variable', 'PKG_OPTIONS.boost-libs=-icu')
        self.assertIn('make variables: EMBERBSD_DARWIN_BOOTSTRAP=yes, EMBERBSD_DARWIN_TOOL_PHASE=initial, PKG_OPTIONS.boost-libs=-icu',
                      graph['provenance']['source'])
        self.assertIn('make-variables', graph['context']['shared_inputs'])
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        self.assertTrue(calls)
        self.assertTrue(all(call['settings']['EMBERBSD_DARWIN_BOOTSTRAP'] == 'yes' and
                            call['settings']['EMBERBSD_DARWIN_TOOL_PHASE'] == 'initial' and
                            call['settings']['PKG_OPTIONS.boost-libs'] == '-icu'
                            for call in calls))

    def test_make_variable_rejects_flags_reserved_names_and_ambiguous_values(self):
        for assignment in ('PKG_OPTIONS.=-icu', 'PKG_OPTIONS..SHELL=x',
                           'PKG_OPTIONS.boost/libs=-icu', 'PKG_OPTIONS.boost:libs=-icu',
                           'PKG_OPTIONS.boost$libs=-icu', 'MAKEFLAGS=-n', 'MAKECONF=/tmp/other.conf',
                           'USE_CROSS_COMPILE=no', 'TARGET_MACHINE_ARCH=aarch64',
                           'EMBERBSD_NATIVE_TOOLSET_VERIFIED=forged',
                           'EMBERBSD_DARWIN_BOOTSTRAP=yes;show-vars',
                           'EMBERBSD_DARWIN_BOOTSTRAP=yes extra',
                           'EMBERBSD_DARWIN_BOOTSTRAP='):
            with self.subTest(assignment=assignment):
                self.assertIn('--make-variable assignment', self.run_export(
                    '--make-variable', assignment, success=False))
        self.assertIn('duplicate --make-variable', self.run_export(
            '--make-variable', 'SAMPLE=yes', '--make-variable', 'SAMPLE=no', success=False))

    def test_native_make_variable_fixes_host_guard_without_changing_targets(self):
        # The real compiler-rt Darwin guard fails a native query when
        # EMBERBSD_DARWIN_SDK_VERSION is absent, even if MAKECONF already
        # selected OSX_SDK_PATH. It does not read MACOSX_DEPLOYMENT_TARGET.
        control = self.run_export()
        control_nodes = self.nodes(control)
        for package in ('devel/generator', 'devel/hostlib'):
            self.packages[package]['_darwin_sdk_guard'] = True
        calls = self.pkgsrc / 'calls.jsonl'
        calls.unlink()
        error = self.run_export(success=False)
        self.assertIn('pkgsrc rejected devel/generator', error)
        self.assertIn('compiler-rt Darwin requires explicit OSX_SDK_PATH and EMBERBSD_DARWIN_SDK_VERSION', error)
        failed = [json.loads(line) for line in calls.read_text().splitlines()]
        generator = [call for call in failed if call['package'] == 'devel/generator']
        self.assertTrue(generator)
        self.assertTrue(all(call['settings']['USE_CROSS_COMPILE'] == 'no' and
                            'EMBERBSD_DARWIN_SDK_VERSION' not in call['settings'] and
                            'MACOSX_DEPLOYMENT_TARGET' not in call['settings']
                            for call in generator))
        calls.unlink()
        graph = self.run_export('--native-make-variable', 'EMBERBSD_DARWIN_SDK_VERSION=27.2')
        nodes = self.nodes(graph)
        native = {'devel/generator', 'devel/hostlib', 'devel/bootstrap'}
        target = {'devel/app', 'devel/library', 'devel/runtime', 'devel/tests'}
        seen = [json.loads(line) for line in calls.read_text().splitlines()]
        self.assertEqual({call['package'] for call in seen}, native | target)
        for call in seen:
            settings = call['settings']
            self.assertNotIn('MACOSX_DEPLOYMENT_TARGET', settings)
            if call['package'] in native:
                self.assertEqual(settings['USE_CROSS_COMPILE'], 'no')
                self.assertEqual(settings['EMBERBSD_DARWIN_SDK_VERSION'], '27.2')
            if call['package'] in target:
                self.assertEqual(settings['USE_CROSS_COMPILE'], 'yes')
                self.assertNotIn('EMBERBSD_DARWIN_SDK_VERSION', settings)
        for key, node in control_nodes.items():
            if key.startswith('target:'):
                self.assertEqual(nodes[key]['input_sha256'], node['input_sha256'], key)
            if key.startswith('host:'):
                self.assertNotEqual(nodes[key]['input_sha256'], node['input_sha256'], key)
        self.assertEqual(graph['context']['shared_inputs']['make-variables'],
                         control['context']['shared_inputs']['make-variables'])
        self.assertNotIn('native-make-variables', control['context']['shared_inputs'])
        self.assertIn('native-make-variables', graph['context']['shared_inputs'])
        self.assertNotEqual(graph['context']['shared_inputs']['native-make-variables'],
                            graph['context']['shared_inputs']['make-variables'])
        self.assertIn('make variables: none', graph['provenance']['source'])
        self.assertIn('native make variables: EMBERBSD_DARWIN_SDK_VERSION=27.2',
                      graph['provenance']['source'])
        self.assertNotIn('EMBERBSD_DARWIN_SDK_VERSION',
                         graph['provenance']['source'].split('; native make variables:')[0])
        calls.unlink()
        parallel = self.run_export('--jobs', '2', '--native-make-variable', 'EMBERBSD_DARWIN_SDK_VERSION=27.2')
        self.assertEqual(graph, parallel)
        calls.unlink()
        self.run_export('--make-variable', 'EMBERBSD_DARWIN_BOOTSTRAP=yes',
                        '--native-make-variable', 'EMBERBSD_DARWIN_SDK_VERSION=27.2')
        combined = [json.loads(line) for line in calls.read_text().splitlines()]
        self.assertTrue(combined)
        self.assertTrue(all(call['settings']['EMBERBSD_DARWIN_BOOTSTRAP'] == 'yes' for call in combined))
        self.assertTrue(all((call['settings'].get('EMBERBSD_DARWIN_SDK_VERSION') == '27.2')
                            == (call['settings']['USE_CROSS_COMPILE'] == 'no') for call in combined))
        for assignment in ('EMBERBSD_DARWIN_SDK_VERSION=', 'USE_CROSS_COMPILE=no',
                           'TARGET_MACHINE_ARCH=aarch64', 'MAKECONF=/tmp/other.conf'):
            with self.subTest(assignment=assignment):
                self.assertIn('--native-make-variable assignment', self.run_export(
                    '--native-make-variable', assignment, success=False))
        self.assertIn('duplicate --native-make-variable', self.run_export(
            '--native-make-variable', 'SAMPLE=yes', '--native-make-variable', 'SAMPLE=no', success=False))
        self.assertIn('conflicting --make-variable and --native-make-variable', self.run_export(
            '--make-variable', 'SAMPLE=yes', '--native-make-variable', 'SAMPLE=no', success=False))

    def test_native_constraint_failure_is_not_resolved_in_python(self):
        self.packages['devel/app']['TOOL_DEPENDS'] = 'generator>=3:../../devel/generator'
        self.assertIn('pkg_admin rejected', self.run_export(success=False))

    def test_target_architecture_mismatch(self):
        self.assertIn('architecture differs', self.run_export('--jobs', '2', '--target', 'amd64', success=False))

    def test_triplet_mismatch(self):
        self.assertIn('triplet differs', self.run_export('--jobs', '2', '--triplet', 'wrong--target', success=False))

    def test_failure_and_skip_reasons_remain_failures(self):
        for key in ('PKG_SKIP_REASON', 'PKG_FAIL_REASON'):
            self.packages['devel/library'][key] = 'provider unavailable'
            self.assertIn('provider unavailable', self.run_export(success=False))
            del self.packages['devel/library'][key]

    def test_shared_include_changes_all_affected_input_hashes(self):
        before = self.nodes(self.run_export())
        (self.pkgsrc / 'shared.mk').write_text('SHARED=changed\n')
        after = self.nodes(self.run_export())
        self.assertTrue(all(before[key]['input_sha256'] != after[key]['input_sha256'] for key in before))

    def test_patch_change_is_local(self):
        before = self.nodes(self.run_export())
        (self.pkgsrc / 'devel/library/patches/patch-one').write_text('repaired\n')
        after = self.nodes(self.run_export())
        self.assertEqual([key for key in before if before[key]['input_sha256'] != after[key]['input_sha256']],
                         ['target:devel/library'])

    def test_failed_inventory_does_not_print_private_values(self):
        self.packages['devel/app']['_inventory_error'] = 'private-makeconf-secret'
        error = self.run_export('--jobs', '2', success=False)
        self.assertIn('variable inventory query failed', error)
        self.assertIn('devel/app (target), exit 2', error)
        self.assertNotIn('private-makeconf-secret', error)
        self.assertNotIn('Global Variables', error)
        self.assertNotIn(str(self.config), error)

        del self.packages['devel/app']['_inventory_error']
        self.packages['devel/generator']['_inventory_error'] = 'private-makeconf-secret'
        error = self.run_export('--jobs', '2', success=False)
        self.assertIn('devel/generator (native)', error)
        self.assertNotIn('private-makeconf-secret', error)
        self.assertNotIn('Global Variables', error)
        self.assertNotIn(str(self.config), error)

    def test_vendor_tree_change_only_changes_consumers(self):
        vendor = self.pkgsrc / 'archivers/vendor/files'
        vendor.mkdir(parents=True)
        source = vendor / 'archive.c'
        source.write_text('original source')
        for package in ('devel/library', 'devel/runtime'):
            self.packages[package]['FILESDIR.libarchive'] = '../../archivers/vendor/files'
        before_graph = self.run_export()
        before = self.nodes(before_graph)
        source.write_text('repaired source')
        after_graph = self.run_export()
        after = self.nodes(after_graph)
        self.assertEqual([key for key in before if before[key]['input_sha256'] != after[key]['input_sha256']],
                         ['target:devel/library', 'target:devel/runtime'])
        self.assertEqual(before_graph['context'], after_graph['context'])
        self.assertEqual(set(before), set(after))
        for key in before:
            self.assertEqual(before[key]['dependencies'], after[key]['dependencies'])

    @unittest.skipUnless(os.environ.get('EMBERBSD_BMAKE'), 'set EMBERBSD_BMAKE for native metadata checks')
    def test_real_bmake_ignores_stale_phase_makevars(self):
        package = self.pkgsrc / 'devel/app'
        cache = package / '.stage-install_makevars.mk'
        cache.write_text('_MAKEVARS_MK=defined\nDEPENDS=stale>=1:../../devel/stale\n')
        (package / 'Makefile').write_text(
            '.if !defined(_MAKEVARS_MK)\n.sinclude "' + str(cache) + '"\n.endif\n'
            'PKGNAME=app-1\nPKGVERSION=1\nMACHINE_ARCH=x86_64\n'
            'MACHINE_GNU_PLATFORM=x86_64--linux\n'
            'DEPENDS?=runtime>=1:../../devel/runtime\nall:\n')
        (self.pkgsrc / 'devel/runtime/Makefile').write_text(
            'PKGNAME=runtime-1\nPKGVERSION=1\nMACHINE_ARCH=x86_64\n'
            'MACHINE_GNU_PLATFORM=x86_64--linux\nall:\n')
        graph = self.run_export('--bmake', os.environ['EMBERBSD_BMAKE'], '--mode', 'native',
                                '--target', 'x86_64', '--triplet', 'x86_64--linux',
                                '--dependency-phase', 'runtime')
        nodes = self.nodes(graph)
        self.assertEqual(set(nodes), {'host:devel/app', 'host:devel/runtime'})
        self.assertEqual(nodes['host:devel/app']['dependencies'],
                         [{'id': 'host:devel/runtime', 'kind': 'runtime', 'patterns': ['runtime>=1']}])
        self.assertTrue(cache.is_file())

    @unittest.skipUnless(os.environ.get('EMBERBSD_BMAKE'), 'set EMBERBSD_BMAKE for native metadata checks')
    def test_real_bmake_expands_vendor_tree(self):
        vendor = self.pkgsrc / 'archivers/vendor/files'
        vendor.mkdir(parents=True)
        source = vendor / 'archive.c'
        source.write_text('original source')
        for package in ('devel/app', 'devel/library'):
            text = ('PKGNAME=' + package.split('/')[1] + '-1\n'
                    'PKGVERSION=1\nMACHINE_ARCH=x86_64\n'
                    'MACHINE_GNU_PLATFORM=x86_64--linux\n')
            if package == 'devel/app':
                text += ('VENDOR=../../archivers/vendor\n'
                         '.for component in libarchive\n'
                         'FILESDIR.${component}=${VENDOR}/files\n.endfor\n')
            (self.pkgsrc / package / 'Makefile').write_text(text + 'all:\n')
        args = ('--bmake', os.environ['EMBERBSD_BMAKE'], '--mode', 'native',
                '--target', 'x86_64', '--triplet', 'x86_64--linux', '--root', 'devel/library')
        before = self.nodes(self.run_export(*args))
        source.write_text('repaired source')
        after = self.nodes(self.run_export(*args))
        self.assertEqual([key for key in before if before[key]['input_sha256'] != after[key]['input_sha256']],
                         ['host:devel/app'])

    @unittest.skipUnless(os.environ.get('EMBERBSD_BMAKE') and os.environ.get('EMBERBSD_MAKECONF'),
                         'set EMBERBSD_BMAKE and selected EMBERBSD_MAKECONF for real bmake checks')
    def test_real_selected_bmake_makeconf_uses_explicit_bootstrap_assignment(self):
        package = self.pkgsrc / 'devel/app'
        (package / 'Makefile').write_text(
            '.if ${EMBERBSD_DARWIN_BOOTSTRAP:Uno} != "yes"\n'
            '.error missing explicit bootstrap make variable\n.endif\n'
            'PKGNAME=app-1\nPKGVERSION=1\nMACHINE_ARCH=x86_64\n'
            'MACHINE_GNU_PLATFORM=x86_64--darwin\nall:\n')
        args = ('--bmake', os.environ['EMBERBSD_BMAKE'],
                '--makeconf', os.environ['EMBERBSD_MAKECONF'], '--mode', 'native',
                '--target', 'x86_64', '--triplet', 'x86_64--darwin',
                '--make-variable', 'EMBERBSD_DARWIN_BOOTSTRAP=yes')
        graph = self.run_export(*args)
        self.assertIn('EMBERBSD_DARWIN_BOOTSTRAP=yes', graph['provenance']['source'])

    def test_external_vendor_filename_is_an_input(self):
        vendor = self.path / 'external vendor files'
        vendor.mkdir()
        source = vendor / 'archive.c'
        source.write_text('same bytes')
        self.packages['devel/library']['FILESDIR.vendor'] = str(vendor)
        before = self.nodes(self.run_export())
        source.rename(vendor / 'renamed.c')
        after = self.nodes(self.run_export())
        self.assertEqual([key for key in before if before[key]['input_sha256'] != after[key]['input_sha256']],
                         ['target:devel/library'])

    def test_missing_distinfo_creation_changes_hash(self):
        self.packages['devel/library']['DISTINFO_FILE'] = 'distinfo'
        before = self.nodes(self.run_export())
        (self.pkgsrc / 'devel/library/distinfo').write_text('SHA512 (source) = fixture\n')
        after = self.nodes(self.run_export())
        self.assertNotEqual(before['target:devel/library']['input_sha256'], after['target:devel/library']['input_sha256'])

    def test_base_pin_changes_context(self):
        before = self.run_export()
        self.base.write_text('changed base receipt\n')
        after = self.run_export()
        self.assertNotEqual(before['context']['base_sha256'], after['context']['base_sha256'])

    def test_host_context_variants_have_distinct_ids(self):
        self.packages['devel/generator']['TOOL_DEPENDS'] = 'bootstrap>=1:../../devel/bootstrap'
        nodes = self.nodes(self.run_export())
        variants = [key for key in nodes if key.startswith('host:devel/bootstrap')]
        self.assertEqual(len(variants), 2)
        self.assertIn('host:devel/bootstrap', variants)

    def test_shared_patch_only_changes_the_consumer(self):
        patch = self.path / 'shared.patch'
        patch.write_text('first')
        self.packages['devel/library']['EMBERBSD_RECIPE_INPUTS'] = str(patch)
        before = self.nodes(self.run_export())
        patch.write_text('second')
        after = self.nodes(self.run_export())
        self.assertEqual([key for key in before if before[key]['input_sha256'] != after[key]['input_sha256']],
                         ['target:devel/library'])

    def test_shared_cargo_patch_only_changes_its_consumer(self):
        registry = self.path / 'registry'
        registry.mkdir()
        records = {'foo-1': {'patch': 'foo.patch'}, 'bar-1': {'patch': 'bar.patch'}}
        (registry / 'registry.json').write_text(json.dumps(records))
        (registry / 'foo.patch').write_text('one')
        (registry / 'bar.patch').write_text('two')
        self.packages['devel/library']['EMBERBSD_CARGO_PATCH_INPUTS'] = f'{registry} selected foo-1'
        before = self.nodes(self.run_export())
        (registry / 'bar.patch').write_text('three')
        self.assertEqual(before, self.nodes(self.run_export()))
        (registry / 'foo.patch').write_text('four')
        after = self.nodes(self.run_export())
        self.assertEqual([key for key in before if before[key]['input_sha256'] != after[key]['input_sha256']],
                         ['target:devel/library'])

    def test_localpatch_change_is_local(self):
        patches = self.path / 'local-patches' / 'devel/library'
        patches.mkdir(parents=True)
        patch = patches / 'patch-local'
        patch.write_text('original local patch')
        self.packages['devel/library']['LOCALPATCHES'] = str(self.path / 'local-patches')
        before = self.nodes(self.run_export())
        patch.write_text('repaired local patch')
        after = self.nodes(self.run_export())
        self.assertEqual([key for key in before if before[key]['input_sha256'] != after[key]['input_sha256']],
                         ['target:devel/library'])

    def test_localpatch_rename_changes_input(self):
        patches = self.path / 'local-patches' / 'devel/library'
        patches.mkdir(parents=True)
        patch = patches / 'patch-a'
        patch.write_text('patch bytes')
        self.packages['devel/library']['LOCALPATCHES'] = str(self.path / 'local-patches')
        before = self.nodes(self.run_export())
        patch.rename(patches / 'patch-z')
        after = self.nodes(self.run_export())
        self.assertNotEqual(before['target:devel/library']['input_sha256'], after['target:devel/library']['input_sha256'])

    def test_export_selection_does_not_change_kept_package_inputs(self):
        policy = self.pkgsrc / 'EMBERBSD-VERSIONS.MK'
        self.packages['devel/app']['.MAKE.MAKEFILES'] = 'Makefile ../../EMBERBSD-VERSIONS.MK'

        def key(contents):
            policy.write_text(contents)
            return self.nodes(self.run_export())['target:devel/app']['input_sha256']

        before = key('EMBERBSD_VERSION_DEPENDENTS+= misc/reader\n')
        self.assertEqual(before, key('EMBERBSD_VERSION_DEPENDENTS+= devel/other\n'))
        self.assertNotEqual(before, key('CFLAGS+= -DCHANGED\n'))

    def test_makefile_comments_do_not_change_any_package_input(self):
        before = self.nodes(self.run_export())
        shared = self.pkgsrc / 'shared.mk'
        shared.write_text('# relocated comment only\n\nSHARED=yes\n')
        after = self.nodes(self.run_export())
        self.assertEqual({name: node['input_sha256'] for name, node in before.items()},
                         {name: node['input_sha256'] for name, node in after.items()})

    def test_local_recipe_change_changes_only_its_node_input(self):
        before = self.nodes(self.run_export())
        recipe = self.pkgsrc / 'devel/library/Makefile'
        recipe.write_text('RECIPE=yes\n')
        after = self.nodes(self.run_export())
        self.assertEqual([name for name in before
                          if before[name]['input_sha256'] != after[name]['input_sha256']],
                         ['target:devel/library'])

    def test_workspace_relocation_and_query_jobs_preserve_graph_identity(self):
        self.toolchain.write_text(json.dumps({
            'compiler': 'GCC 16.1', 'target_abi': 'aarch64-netbsd-elf',
            'flags': ['-O2', '-mcpu=cortex-a55'], 'tool': str(self.path / 'tools/bin/cc')}))
        self.base.write_text(json.dumps({
            'target': 'aarch64', 'archive_sha256': 'a' * 64,
            'sysroot': str(self.path / 'sysroot')}))
        self.config.write_text('EMBERBSD_CROSS_TOOLS=' + str(self.path / 'tools') + '\n'
                               'EMBERBSD_CROSS_SYSROOT=' + str(self.path / 'sysroot') + '\n'
                               '# initial location\n')
        before = self.run_export('--jobs', '1', environment={
            'PATH': str(self.path), 'HOME': str(self.path / 'home'),
            'TMPDIR': str(self.path / 'scratch')})
        relocated = self.path.with_name(self.path.name + '-relocated')
        self.addCleanup(shutil.rmtree, relocated, ignore_errors=True)
        self.path.rename(relocated)
        self.path = relocated
        self.pkgsrc = relocated / 'pkgsrc'
        self.config = relocated / 'mk.conf'
        self.toolchain = relocated / 'toolchain.json'
        self.base = relocated / 'base.json'
        self.bmake = relocated / 'bmake'
        self.pkg_admin = relocated / 'pkg_admin'
        self.toolchain.write_text(json.dumps({
            'compiler': 'GCC 16.1', 'target_abi': 'aarch64-netbsd-elf',
            'flags': ['-O2', '-mcpu=cortex-a55'], 'tool': str(relocated / 'tools/bin/cc')}))
        self.base.write_text(json.dumps({
            'target': 'aarch64', 'archive_sha256': 'a' * 64,
            'sysroot': str(relocated / 'sysroot')}))
        self.config.write_text('EMBERBSD_CROSS_TOOLS=' + str(relocated / 'tools') + '\n'
                               'EMBERBSD_CROSS_SYSROOT=' + str(relocated / 'sysroot') + '\n'
                               '# moved\n')
        after = self.run_export('--jobs', '3', environment={
            'PATH': str(relocated), 'HOME': str(relocated / 'home'),
            'TMPDIR': str(relocated / 'scratch')})
        self.maxDiff = None
        self.assertEqual(before['context'], after['context'])
        self.assertEqual(before['nodes'], after['nodes'])
        self.toolchain.write_text(json.dumps({
            'compiler': 'GCC 16.2', 'target_abi': 'aarch64-netbsd-elf',
            'flags': ['-O2', '-mcpu=cortex-a55'], 'tool': str(relocated / 'tools/bin/cc')}))
        newer_compiler = self.run_export('--jobs', '2')
        self.assertNotEqual(before['context']['toolchain_sha256'],
                            newer_compiler['context']['toolchain_sha256'])

    def test_make_job_count_does_not_change_graph_inputs(self):
        self.config.write_text('.MAKEFLAGS: -j 4\nMAKE_JOBS=4\n')
        baseline = self.run_export()
        self.config.write_text('.MAKEFLAGS: -j 12\nMAKE_JOBS=12\n')
        changed = self.run_export('--make-variable', 'MAKE_JOBS=12', '--jobs', '3')
        self.assertEqual(baseline['nodes'], changed['nodes'])
        self.assertEqual(baseline['context'], changed['context'])

    def test_make_jobs_safe_remains_a_makeconf_input(self):
        self.config.write_text('MAKE_JOBS_SAFE=no\n')
        baseline = self.run_export()
        self.config.write_text('MAKE_JOBS_SAFE=yes\n')
        changed = self.run_export()
        self.assertNotEqual(baseline['context']['shared_inputs']['makeconf'],
                            changed['context']['shared_inputs']['makeconf'])

    def test_default_and_explicit_object_directory_share_keys(self):
        self.config.write_text('CFLAGS+=-O2\n')
        baseline = self.run_export()
        self.config.write_text('CFLAGS+=-O2\nWRKOBJDIR = /work/objects # storage\n')
        moved = self.run_export()
        self.assertEqual(baseline['context'], moved['context'])
        self.config.write_text('CFLAGS+=-O3\nWRKOBJDIR = /work/objects\n')
        self.assertNotEqual(baseline['context'], self.run_export()['context'])

    def test_known_workspace_path_values_are_relocatable(self):
        # Move the tool search path with the fixture prefix. The test host
        # can have its own installation in /opt/emberbsd.
        self.config.write_text(
            'EMBERBSD_BUILD_ROOT=/work/first\n'
            'EMBERBSD_HOST_MAKECONF=/work/first/native.mk.conf\n'
            'EMBERBSD_CROSS_HOST_PREFIX=/opt/emberbsd\n'
            'WRKOBJDIR=/opt/emberbsd/obj-ports-main\n'
            'PACKAGES=/opt/emberbsd/packages-aarch64\n'
            'DISTDIR=/opt/emberbsd/distfiles\n'
            'EMBERBSD_CROSS_TOOLS=/opt/emberbsd/tools\n'
            'EMBERBSD_CROSS_SYSROOT=/opt/emberbsd/sysroot\n')
        baseline = self.run_export(environment={'PATH': '/opt/emberbsd/bin'})
        self.config.write_text(
            'EMBERBSD_BUILD_ROOT=/work/second\n'
            'EMBERBSD_HOST_MAKECONF=/work/second/native.mk.conf\n'
            'EMBERBSD_CROSS_HOST_PREFIX=/devel/prefix\n'
            'WRKOBJDIR=/opt/emberbsd/obj-project-two\n'
            'PACKAGES=/mnt/packages-aarch64\n'
            'DISTDIR=/mnt/distfiles\n'
            'EMBERBSD_CROSS_TOOLS=/mnt/emberbsd/tools\n'
            'EMBERBSD_CROSS_SYSROOT=/mnt/emberbsd/sysroot\n')
        changed = self.run_export(environment={'PATH': '/devel/prefix/bin'})
        self.assertEqual(baseline['context']['shared_inputs']['makeconf'],
                         changed['context']['shared_inputs']['makeconf'])
        self.assertEqual(baseline['context'], changed['context'])

    def test_ambient_path_entries_outside_selected_roots_do_not_change_graph_key(self):
        self.config.write_text('CFLAGS=-O2\n')
        first = self.run_export(environment={'PATH': '/usr/bin:/opt/homebrew/bin'})
        second = self.run_export(environment={'PATH': '/usr/bin:/opt/another-prefix/bin'})
        self.assertEqual(first['context'], second['context'])
        self.assertEqual(first['nodes'], second['nodes'])
        self.packages['devel/app']['_PATH_ORIG'] = \
            '/sdk/selected/bin:/usr/bin:/opt/homebrew/bin'
        recursive_first = self.nodes(self.run_export(environment={
            'PATH': '/usr/bin:/opt/homebrew/bin'}))['target:devel/app']['input_sha256']
        self.packages['devel/app']['_PATH_ORIG'] = \
            '/sdk/selected/bin:/usr/bin:/opt/another-prefix/bin'
        recursive_second = self.nodes(self.run_export(environment={
            'PATH': '/usr/bin:/opt/another-prefix/bin'}))['target:devel/app']['input_sha256']
        self.assertEqual(recursive_first, recursive_second)
        self.packages['devel/app']['_PATH_ORIG'] = \
            '/sdk/other/bin:/usr/bin:/opt/another-prefix/bin'
        recursive_selected_change = self.nodes(self.run_export(environment={
            'PATH': '/usr/bin:/opt/another-prefix/bin'}))['target:devel/app']['input_sha256']
        self.assertNotEqual(recursive_first, recursive_selected_change)

    def test_loaded_profile_names_and_comments_do_not_bind_the_checkout(self):
        def node(directory, data):
            directory.mkdir(exist_ok=True)
            self.config = directory / 'mk.conf'
            self.config.write_text('.include "${.PARSEDIR}/EMBERBSD-DEFAULTS-MK.CONF"\n')
            defaults = directory / 'EMBERBSD-DEFAULTS-MK.CONF'
            defaults.write_text(data)
            self.packages['devel/app']['.MAKE.MAKEFILES'] = shlex.join(
                ['Makefile', str(self.config), str(defaults)])
            return self.nodes(self.run_export())['target:devel/app']['input_sha256']

        first = node(self.path / 'first', 'CFLAGS=-O2\n')
        second = self.path / 'second'
        self.assertEqual(first, node(second, '# local note\nCFLAGS=-O2\n'))
        self.assertNotEqual(first, node(second, 'CFLAGS=-O3\n'))

    def test_makeconf_directory_root_tracks_siblings_and_keeps_other_external_paths(self):
        config_dir = self.path / 'selected-config'
        config_dir.mkdir()
        makeconf = config_dir / 'mk.conf'
        makeconf.write_text('# configuration\n')
        sibling = config_dir / 'native-tools.mk'
        sibling.write_text('NATIVE_TOOLS=yes\n')
        external = self.path / 'other-config' / 'native-tools.mk'
        external.parent.mkdir()
        external.write_text('NATIVE_TOOLS=yes\n')
        exporter = object.__new__(graph.Exporter)
        exporter.args = types.SimpleNamespace(
            pkgsrc=self.pkgsrc, sdk_source=self.sdk_source, makeconf=makeconf,
            bmake=self.bmake, pkg_admin=self.pkg_admin,
            toolchain_input=None, base_input=None)
        exporter.makeconf = makeconf.resolve()
        exporter.bmake = self.bmake.resolve()
        exporter.pkg_admin = self.pkg_admin.resolve()
        roots = exporter._path_roots()
        self.assertEqual(graph.normalize_path(str(sibling.resolve()), roots),
                         '@MAKECONF_DIR@/native-tools.mk')
        self.assertEqual(graph.normalize_path(str(makeconf.resolve()), roots), '@MAKECONF@')
        self.assertEqual(graph.normalize_path(str(external.resolve()), roots), str(external.resolve()))

    def test_native_profile_parent_has_a_distinct_makeconf_token(self):
        checkout = SCRIPT.parent.parent
        makeconf = checkout / 'profiles/common-build-tools/cross/mk.conf'
        exporter = object.__new__(graph.Exporter)
        exporter.args = types.SimpleNamespace(
            pkgsrc=self.pkgsrc, sdk_source=self.sdk_source, makeconf=makeconf,
            bmake=self.bmake, pkg_admin=self.pkg_admin,
            toolchain_input=None, base_input=None)
        exporter.makeconf = makeconf.resolve()
        exporter.bmake = self.bmake.resolve()
        exporter.pkg_admin = self.pkg_admin.resolve()
        roots = exporter._path_roots()
        parent_makeconf = makeconf.parent.parent / 'mk.conf'
        sibling = makeconf.parent / 'native-tools.mk'
        self.assertEqual(graph.normalize_path(str(parent_makeconf.resolve()), roots),
                         '@MAKECONF_PROFILE@/mk.conf')
        self.assertEqual(graph.normalize_path(str(sibling.resolve()), roots),
                         '@MAKECONF_DIR@/native-tools.mk')

    def test_configured_symlink_roots_normalize_resolved_manifest_paths(self):
        target = self.path / 'stages/sysroot-next'
        target.mkdir(parents=True)
        alias = self.path / 'sysroot-alias'
        alias.symlink_to(target, target_is_directory=True)
        self.base.write_text(json.dumps({'sysroot': str(target.resolve()),
                                         'target_abi': 'aarch64-netbsd'}))
        self.config.write_text('EMBERBSD_CROSS_SYSROOT=' + str(alias) + '\n')
        alias_graph = self.run_export()
        self.config.write_text('EMBERBSD_CROSS_SYSROOT=' + str(target) + '\n')
        target_graph = self.run_export()
        self.assertEqual(alias_graph['context']['base_sha256'],
                         target_graph['context']['base_sha256'])

    def test_unrecognized_flags_and_patch_paths_remain_inputs(self):
        patch = self.pkgsrc / 'devel/library/patches/patch-one'
        self.config.write_text('CFLAGS=-O2 -mcpu=cortex-a55\n')
        baseline = self.run_export()
        self.config.write_text('CFLAGS=-O3 -mcpu=cortex-a55\n')
        flag_change = self.run_export()
        self.assertNotEqual(baseline['context']['shared_inputs']['makeconf'],
                            flag_change['context']['shared_inputs']['makeconf'])
        old = patch.read_text()
        patch.write_text(old + '\n# /opt/emberbsd/obj-ports-main\n')
        patch_change = self.nodes(self.run_export())
        self.assertNotEqual(self.nodes(flag_change)['target:devel/library']['input_sha256'],
                            patch_change['target:devel/library']['input_sha256'])

    def test_cycle_is_rejected_by_sdk(self):
        self.packages['devel/library']['DEPENDS'] = 'app>=1:../../devel/app'
        self.assertIn('cycle', self.run_export(success=False))

    def test_diagnostic_graph_is_written_on_lock_failure(self):
        self.packages['devel/library']['DEPENDS'] = 'app>=1:../../devel/app'
        diagnostic = self.path / 'diagnostic-cycle.json'
        error = self.run_export('--diagnostic-graph', str(diagnostic), success=False)
        self.assertIn('dependency cycle:', error)
        self.assertIn('-[runtime]->', error)
        self.assertTrue(diagnostic.is_file())
        graph = json.loads(diagnostic.read_text())
        self.assertEqual(graph['schema'], 'ports-graph-v1')

    def test_diagnostic_graph_is_not_created_for_valid_graph(self):
        diagnostic = self.path / 'diagnostic-success.json'
        self.run_export('--diagnostic-graph', str(diagnostic))
        self.assertFalse(diagnostic.exists())

    def test_build_phase_separates_perl_gmake_test_cycle(self):
        # Actual pkgsrc relationship: Perl builds with GNU make; GNU make
        # tests with Perl. The test dependency is not a build prerequisite.
        for package in ('lang/perl5', 'devel/gmake'):
            directory = self.pkgsrc / package
            directory.mkdir(parents=True)
            (directory / 'Makefile').write_text('# pkgsrc phase fixture\n')
        self.packages['devel/app']['TOOL_DEPENDS'] = 'perl5>=1:../../lang/perl5'
        self.packages['lang/perl5'] = {'TOOL_DEPENDS': 'gmake>=1:../../devel/gmake'}
        self.packages['devel/gmake'] = {'TEST_DEPENDS': 'perl5>=1:../../lang/perl5'}
        self.assertIn('cycle', self.run_export(success=False))
        nodes = self.nodes(self.run_export('--dependency-phase', 'build'))
        self.assertIn({'id': 'target:devel/runtime', 'kind': 'runtime', 'patterns': ['runtime>=1']},
                      nodes['target:devel/app']['dependencies'])
        self.assertIn('host:devel/gmake', nodes)
        self.assertTrue(any(key.startswith('host:lang/perl5@') for key in nodes))
        self.assertFalse(any(edge['kind'] == 'test' for node in nodes.values()
                             for edge in node['dependencies']))
        self.assertIn({'owner': 'host:devel/gmake', 'role': 'host',
                       'package_path': 'lang/perl5', 'pattern': 'perl5>=1'},
                      self.last_inventory['requirements'])
        self.assertIn({'owner': 'target:devel/app', 'role': 'target',
                       'package_path': 'devel/tests', 'pattern': 'tests>=1'},
                      self.last_inventory['requirements'])
        self.assertEqual(self.last_inventory['status'], 'test-depends-and-tests-pending')

    def test_build_phase_retains_real_build_cycle_guard(self):
        self.packages['devel/library']['DEPENDS'] = 'app>=1:../../devel/app'
        self.assertIn('cycle', self.run_export('--dependency-phase', 'build', success=False))

    def test_dependency_phase_is_a_shared_input(self):
        self.packages['devel/app']['TEST_DEPENDS'] = ''
        all_graph = self.run_export()
        build_graph = self.run_export('--dependency-phase', 'build')
        self.assertEqual(all_graph['nodes'], build_graph['nodes'])
        self.assertNotEqual(all_graph['context']['shared_inputs']['dependency-phase'],
                            build_graph['context']['shared_inputs']['dependency-phase'])
        self.assertIn('build', build_graph['provenance']['source'])

    def test_build_phase_requires_separate_pending_test_inventory(self):
        self.assertIn('requires --test-requirements-output', self.run_export(
            '--dependency-phase', 'build', inventory=False, success=False))

    def test_existing_inventory_is_not_overwritten(self):
        inventory = self.path / 'existing.json'
        inventory.write_text('preserve')
        self.assertIn('must not exist', self.run_export('--dependency-phase', 'build',
            '--test-requirements-output', str(inventory), inventory=False, success=False))
        self.assertEqual(inventory.read_text(), 'preserve')

    def test_recursive_environment_changes_child_inputs(self):
        self.packages['devel/app']['PKGSRC_MAKE_ENV'] = 'CFLAGS=-O0'
        before = self.nodes(self.run_export())
        self.packages['devel/app']['PKGSRC_MAKE_ENV'] = 'CFLAGS=-O2'
        after = self.nodes(self.run_export())
        self.assertNotEqual(before['target:devel/library']['input_sha256'], after['target:devel/library']['input_sha256'])

    def test_file_digest_cache_reuses_unchanged_files_and_rehashes_stat_changes(self):
        spec = importlib.util.spec_from_file_location('export_build_graph', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        args = types.SimpleNamespace(make_variable=[], native_make_variable=[], pkgsrc=self.pkgsrc,
                                     makeconf=self.config, bmake=self.bmake,
                                     pkg_admin=self.pkg_admin, mode='cross',
                                     toolchain_input=self.toolchain)
        calls = []

        def hash_file(path):
            calls.append(path)
            if path.is_symlink():
                raise OSError('expected a regular file')
            return hashlib.sha256(path.read_bytes()).hexdigest()

        exporter = module.Exporter(args, hash_file)
        path = self.path / 'memoized-input'
        path.write_text('first bytes\n')
        first = exporter.file_digest(path)
        self.assertEqual(exporter.file_digest(path), first)
        self.assertEqual(len(calls), 1)
        path.write_text('changed bytes with a new size\n')
        self.assertNotEqual(exporter.file_digest(path), first)
        self.assertEqual(len(calls), 2)
        target = self.path / 'memoized-target'
        path.rename(target)
        path.symlink_to(target)
        with self.assertRaisesRegex(OSError, 'regular file'):
            exporter.file_digest(path)
        self.assertEqual(len(calls), 3)

        target.write_text("VALUE=one # a comment\n")
        raw = exporter.file_digest(target)
        with patch.object(exporter, '_hash_makefile', wraps=exporter._hash_makefile) as normalize:
            first = exporter.normalized_make_digest(target)
            self.assertNotEqual(raw, first)
            self.assertEqual(exporter.normalized_make_digest(path), first)
            normalize.assert_called_once()
            target.write_text("VALUE=changed\n")
            self.assertNotEqual(exporter.normalized_make_digest(path), first)
            self.assertEqual(normalize.call_count, 2)

    def test_additional_constraint_belongs_to_consumer(self):
        self.packages['devel/tests']['DEPENDS'] = 'library>=0:../../devel/library'
        before = self.nodes(self.run_export())
        self.packages['devel/tests']['DEPENDS'] = 'library>=1:../../devel/library'
        after = self.nodes(self.run_export())
        self.assertEqual(before['target:devel/library'], after['target:devel/library'])
        self.assertNotEqual(before['target:devel/tests']['dependencies'], after['target:devel/tests']['dependencies'])

    def test_same_version_different_native_variant_is_rejected(self):
        self.packages['devel/tests']['DEPENDS'] = 'library>=0:../../devel/library'
        self.packages['devel/library']['_options_by_required'] = {
            'library>=0': 'debug', 'library>=1': 'normal'}
        self.assertIn('conflicting package variants', self.run_export(success=False))

    def test_root_and_dependency_variant_is_rejected(self):
        self.packages['devel/library']['_options_by_required'] = {'library>=1': 'normal'}
        self.assertIn('conflicting package variants', self.run_export('--root', 'devel/library', success=False))

    def test_parent_escape_is_refused(self):
        self.packages['devel/app']['DEPENDS'] = 'other>=1:../../../../other'
        self.run_export(success=False)

    def test_closure_limit(self):
        self.assertIn('exceeds --max-nodes', self.run_export('--max-nodes', '2', success=False))

    HOST_CYCLE = (
        'pkgtools/cwrappers', 'pkgtools/libnbcompat', 'sysutils/coreutils',
        'devel/gettext-lib', 'devel/libtool-base', 'devel/m4', 'devel/nbpatch',
    )
    HOST_CYCLE_EDGES = (
        ('host:pkgtools/cwrappers', 'build', 'host:pkgtools/libnbcompat'),
        ('host:pkgtools/libnbcompat', 'tool', 'host:sysutils/coreutils'),
        ('host:sysutils/coreutils', 'runtime', 'host:devel/gettext-lib'),
        ('host:devel/gettext-lib', 'tool', 'host:devel/libtool-base'),
        ('host:devel/libtool-base', 'runtime', 'host:devel/m4'),
        ('host:devel/m4', 'tool', 'host:devel/nbpatch'),
        ('host:devel/nbpatch', 'tool', 'host:pkgtools/cwrappers'),
    )

    def add_package(self, package, metadata=None):
        directory = self.pkgsrc / package
        directory.mkdir(parents=True, exist_ok=True)
        makefile = directory / 'Makefile'
        if not makefile.exists():
            makefile.write_text('# Native metadata fixture\n')
        self.packages[package] = metadata or {}

    def install_host_cycle(self, direct_tools=False):
        links = {
            'pkgtools/cwrappers': ('BUILD_DEPENDS', 'libnbcompat>=1:../../pkgtools/libnbcompat'),
            'pkgtools/libnbcompat': ('TOOL_DEPENDS', 'coreutils>=1:../../sysutils/coreutils'),
            'sysutils/coreutils': ('DEPENDS', 'gettext-lib>=1:../../devel/gettext-lib'),
            'devel/gettext-lib': ('TOOL_DEPENDS', 'libtool-base>=1:../../devel/libtool-base'),
            'devel/libtool-base': ('DEPENDS', 'm4>=1:../../devel/m4'),
            'devel/m4': ('TOOL_DEPENDS', 'nbpatch>=1:../../devel/nbpatch'),
            'devel/nbpatch': ('TOOL_DEPENDS', 'cwrappers>=1:../../pkgtools/cwrappers'),
        }
        for package, (variable, value) in links.items():
            self.add_package(package, {'PKGVERSION': '1', variable: value})
        tools = self.HOST_CYCLE if direct_tools else ('pkgtools/cwrappers',)
        self.packages['devel/app'] = {'TOOL_DEPENDS': ' '.join(
            package.split('/')[1] + '>=1:../../' + package for package in tools)}

    def enable_host_db(self, names, *, command=None, mutate=None):
        host = self.path / 'host-db'
        target = self.path / 'target-db'
        host.mkdir()
        target.mkdir()
        (host / 'names').write_text(''.join(name + '\n' for name in names))
        if mutate is not None:
            (host / 'names-after').write_text(''.join(name + '\n' for name in mutate))
        info = self.path / 'pkg_info'
        info.write_text('#!' + sys.executable + '\n' + r'''
import pathlib, sys
args = sys.argv[1:]
if len(args) < 2 or args[0] != '-K':
    print('pkg_info expected -K', file=sys.stderr)
    sys.exit(2)
db = pathlib.Path(args[1])
names = [line for line in (db / 'names').read_text().splitlines() if line]
rest = args[2:]
if rest == ['-e', '*']:
    marker = db / 'reads'
    count = int(marker.read_text()) if marker.exists() else 0
    marker.write_text(str(count + 1))
    alternate = db / 'names-after'
    if count >= 1 and alternate.exists():
        names = [line for line in alternate.read_text().splitlines() if line]
    sys.stdout.write(''.join(name + '\n' for name in names))
    sys.exit(0 if names else 1)
if rest[:1] == ['-e'] and len(rest) == 2:
    pattern = rest[1]
    if pattern.startswith('explode'):
        print('pkg_info -e refused the pattern', file=sys.stderr)
        sys.exit(2)
    if '>=' in pattern:
        base, version = pattern.split('>=', 1)
        for name in names:
            prefix = base + '-'
            suffix = name[len(prefix):]
            if name.startswith(prefix) and suffix.isdigit() and version.isdigit() and int(suffix) >= int(version):
                print(name)
                sys.exit(0)
        sys.exit(1)
    for name in names:
        if name == pattern or name.startswith(pattern + '-'):
            print(name)
            sys.exit(0)
    sys.exit(1)
print('unsupported pkg_info invocation', file=sys.stderr)
sys.exit(2)
''')
        info.chmod(0o755)
        selected = command or (str(info) + ' -K ' + str(host))
        (self.pkgsrc / 'host-current.json').write_text(json.dumps({
            'verified': 'verified-native',
            'vars': {'PKG_INFO': selected, '_HOST_PKG_DBDIR': str(host),
                     '_PKG_DBDIR': str(target)}}))
        return info, host, target

    def assert_host_cycle(self, text):
        self.assertIn('dependency cycle: ', text)
        body = text.split('dependency cycle: ', 1)[1].splitlines()[0].strip()
        parts = re.split(r' -\[(\w+)\]-> ', body)
        nodes = [parts[0]]
        edges = []
        for index in range(1, len(parts), 2):
            edges.append((nodes[-1], parts[index], parts[index + 1]))
            nodes.append(parts[index + 1])
        self.assertEqual(nodes[0], nodes[-1])
        self.assertEqual(len(edges), len(self.HOST_CYCLE_EDGES))
        for offset in range(len(self.HOST_CYCLE_EDGES)):
            rotated = self.HOST_CYCLE_EDGES[offset:] + self.HOST_CYCLE_EDGES[:offset]
            if edges == list(rotated):
                return
        self.fail('unexpected host cycle: ' + body)

    def host_names(self, versions):
        return [package.split('/')[1] + '-' + versions.get(package, '1')
                for package in self.HOST_CYCLE]

    def test_host_bootstrap_cycle_fails_without_host_current(self):
        self.install_host_cycle()
        self.assert_host_cycle(self.run_export('--dependency-phase', 'build', success=False))

    def test_current_host_packages_keep_only_runtime_depends(self):
        self.install_host_cycle(direct_tools=True)
        versions = {package: '1' for package in self.HOST_CYCLE}
        versions['pkgtools/cwrappers'] = '2'
        info, host, _target = self.enable_host_db(self.host_names(versions))
        graph = self.run_export('--dependency-phase', 'build', '--host-current')
        nodes = self.nodes(graph)
        for package in self.HOST_CYCLE:
            self.assertTrue(any(key.startswith('host:' + package) for key in nodes), package)
        self.assertIn('host:devel/gettext-lib', nodes)
        self.assertIn('host:devel/m4', nodes)
        coreutils = next(key for key in nodes if key.startswith('host:sysutils/coreutils@'))
        libtool = next(key for key in nodes if key.startswith('host:devel/libtool-base@'))
        self.assertIn({'id': 'host:devel/gettext-lib', 'kind': 'runtime', 'patterns': ['gettext-lib>=1']}, nodes[coreutils]['dependencies'])
        self.assertIn({'id': 'host:devel/m4', 'kind': 'runtime', 'patterns': ['m4>=1']}, nodes[libtool]['dependencies'])
        for key, node in nodes.items():
            if key.startswith('host:'):
                self.assertEqual([edge['kind'] for edge in node['dependencies'] if edge['kind'] != 'runtime'], [])
        shared = graph['context']['shared_inputs']
        argv = ['@HOST_PKG_INFO@', '-K', '@HOST_PKG_DBDIR@']
        canonical = lambda value: json.dumps(value, sort_keys=True, separators=(',', ':')).encode()
        self.assertEqual(shared['host-pkg-info-argv'], hashlib.sha256(canonical(argv)).hexdigest())
        self.assertEqual(shared['host-pkg-info-binary'], hashlib.sha256(info.read_bytes()).hexdigest())
        self.assertNotIn('host-pkg-names', shared)
        self.assertIn('host current package database', graph['provenance']['source'])
        calls = [json.loads(line) for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        discovery = [call for call in calls if call.get('package') == 'pkgtools/pkg_install']
        self.assertGreaterEqual(sum(call['variable'] == 'EMBERBSD_NATIVE_TOOLSET_VERIFIED'
                                    for call in discovery), 1)
        self.assertNotIn('USE_CROSS_COMPILE', discovery[0]['settings'])
        database_queries = [call for call in discovery
                            if call['variable'] in ('PKG_INFO', '_HOST_PKG_DBDIR', '_PKG_DBDIR')]
        self.assertEqual([call['variable'] for call in database_queries],
                         ['PKG_INFO', '_HOST_PKG_DBDIR', '_PKG_DBDIR'])
        self.assertEqual(database_queries[0]['settings']['USE_CROSS_COMPILE'], 'no')
        self.assertNotIn('EMBERBSD_NATIVE_TOOLSET_VERIFIED', database_queries[0]['settings'])
        self.assertEqual(database_queries[0]['verified_env'], 'verified-native')
        self.assertNotIn('USE_CROSS_COMPILE', database_queries[2]['settings'])

    def test_old_host_packages_keep_the_bootstrap_cycle(self):
        self.install_host_cycle(direct_tools=True)
        self.enable_host_db(self.host_names({package: '0' for package in self.HOST_CYCLE}))
        self.assert_host_cycle(self.run_export('--dependency-phase', 'build', '--host-current', success=False))

    def test_partial_runtime_providers_do_not_break_the_cycle(self):
        self.install_host_cycle(direct_tools=True)
        versions = {package: '0' for package in self.HOST_CYCLE}
        versions['sysutils/coreutils'] = '1'
        versions['devel/libtool-base'] = '1'
        self.enable_host_db(self.host_names(versions))
        self.assert_host_cycle(self.run_export('--dependency-phase', 'build', '--host-current', success=False))

    def test_host_current_rejects_the_target_package_database(self):
        self.install_host_cycle(direct_tools=True)
        info, _host, target = self.enable_host_db(self.host_names({}))
        payload = json.loads((self.pkgsrc / 'host-current.json').read_text())
        payload['vars']['PKG_INFO'] = str(info) + ' -K ' + str(target)
        (self.pkgsrc / 'host-current.json').write_text(json.dumps(payload))
        self.assertIn('target package database', self.run_export('--host-current', success=False))

    def test_host_current_does_not_change_a_target_cycle(self):
        self.add_package('devel/marker', {'PKGVERSION': '1'})
        self.packages['devel/app'] = {
            'DEPENDS': 'library>=1:../../devel/library',
            'BUILD_DEPENDS': 'marker>=1:../../devel/marker'}
        self.packages['devel/library'] = {'DEPENDS': 'app>=1:../../devel/app'}
        self.enable_host_db(['app-1', 'library-1', 'marker-1'])
        text = self.run_export('--host-current', success=False)
        self.assertIn('target:devel/app -[runtime]-> target:devel/library -[runtime]-> target:devel/app', text)
        calls = [json.loads(line)['package'] for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        self.assertIn('devel/marker', calls)

    def test_host_provider_must_satisfy_the_incoming_requirement(self):
        self.add_package('devel/alias', {
            'PKGBASE': 'aliasbase', 'PKGNAME': 'alias-tool-1', 'PKGVERSION': '1',
            'BUILD_DEPENDS': 'broken>=1:../../devel/broken'})
        self.add_package('devel/broken', {'PKG_FAIL_REASON': 'host node needs a source build'})
        self.packages['devel/app'] = {'TOOL_DEPENDS': 'alias-tool>=1:../../devel/alias'}
        self.enable_host_db(['aliasbase-4'])
        self.assertIn('host node needs a source build', self.run_export('--host-current', success=False))

    def test_later_exact_requirement_reopens_host_build(self):
        self.packages['devel/app'] = {'TOOL_DEPENDS': 'generator>=2:../../devel/generator',
                                      'DEPENDS': 'runtime>=1:../../devel/runtime'}
        self.packages['devel/runtime'] = {'DEPENDS': 'tests>=1:../../devel/tests'}
        self.packages['devel/tests'] = {'TOOL_DEPENDS': 'generator-2:../../devel/generator'}
        self.enable_host_db(['generator-3'])
        serial = self.run_export('--host-current')
        self.assertEqual(serial, self.run_export('--host-current', '--jobs', '3'))
        self.assertIn('host:devel/hostlib', self.nodes(serial))

    def test_only_selected_host_provider_changes_input(self):
        self.packages['devel/app'] = {'TOOL_DEPENDS': 'generator>=2:../../devel/generator'}
        _, host, _ = self.enable_host_db(['generator-2'])
        before = self.run_export('--host-current')
        (host / 'names').write_text('generator-2\nunrelated-9\n')
        self.assertEqual(before, self.run_export('--host-current'))
        (host / 'names').write_text('generator-3\nunrelated-9\n')
        after = self.run_export('--host-current')
        self.assertEqual(before['context'], after['context'])
        old_nodes, new_nodes = self.nodes(before), self.nodes(after)
        changed = [key for key in old_nodes if old_nodes[key] != new_nodes[key]]
        self.assertEqual(len(changed), 1)
        self.assertTrue(changed[0].startswith('host:devel/generator@'))

    @unittest.skipUnless(os.environ.get('EMBERBSD_PKG_INFO'), 'select pkg_info for registry integration')
    def test_host_registration_without_a_pkgname_build_variable(self):
        host = self.path / 'host-db'
        info = os.environ['EMBERBSD_PKG_INFO']
        self.enable_host_db([], command=shlex.join([info, '-K', str(host)]))
        self.packages['devel/app'] = {'TOOL_DEPENDS': 'generator>=2:../../devel/generator'}
        self.assertIn('host:devel/hostlib', self.nodes(self.run_export('--host-current')))
        registered = host / 'generator-2'
        registered.mkdir()
        (registered / '+CONTENTS').write_text('@name generator-2\n@cwd /usr/pkg\n')
        (registered / '+BUILD_INFO').write_text('PKGPATH=devel/generator\n')
        self.assertNotIn('host:devel/hostlib', self.nodes(self.run_export('--host-current')))

    def test_host_database_mutation_fails_closed(self):
        self.install_host_cycle(direct_tools=True)
        names = self.host_names({})
        self.enable_host_db(names, mutate=['cwrappers-1'])
        self.assertIn('host package database changed', self.run_export('--host-current', success=False))

    def test_pkg_info_error_fails_closed(self):
        self.add_package('devel/explode', {'PKGBASE': 'explode', 'PKGNAME': 'explode-1', 'PKGVERSION': '1'})
        self.packages['devel/app'] = {'TOOL_DEPENDS': 'explode>=1:../../devel/explode'}
        self.enable_host_db(['explode-1'])
        self.assertIn('pkg_info -e failed', self.run_export('--host-current', success=False))

    def test_current_host_keeps_test_inventory_without_querying_tests(self):
        self.install_host_cycle(direct_tools=True)
        self.add_package('lang/perl', {'PKG_FAIL_REASON': 'test dependency must not be queried'})
        self.packages['pkgtools/cwrappers']['TEST_DEPENDS'] = 'perl>=1:../../lang/perl'
        self.enable_host_db(self.host_names({}))
        graph = self.run_export('--dependency-phase', 'build', '--host-current')
        self.assertEqual(self.last_inventory['requirements'], [{
            'owner': next(key for key in self.nodes(graph) if key.startswith('host:pkgtools/cwrappers@')),
            'role': 'host', 'package_path': 'lang/perl', 'pattern': 'perl>=1'}])
        calls = [json.loads(line)['package'] for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        self.assertNotIn('lang/perl', calls)

    def test_current_host_does_not_query_indirect_dependencies(self):
        self.install_host_cycle(direct_tools=True)
        self.add_package('devel/hidden', {'PKG_FAIL_REASON': 'indirect dependency must not be queried'})
        self.packages['sysutils/coreutils']['INDIRECT_DEPENDS'] = 'hidden>=1:../../devel/hidden'
        self.packages['sysutils/coreutils']['INDIRECT_BUILD_DEPENDS'] = 'hidden>=1:../../devel/hidden'
        self.enable_host_db(self.host_names({}))
        self.run_export('--dependency-phase', 'build', '--host-current')
        calls = [json.loads(line)['package'] for line in (self.pkgsrc / 'calls.jsonl').read_text().splitlines()]
        self.assertNotIn('devel/hidden', calls)

    def test_duplicate_host_pkgname_fails_closed(self):
        self.install_host_cycle()
        _info, host, _target = self.enable_host_db(['cwrappers-1'])
        (host / 'names').write_text('cwrappers-1\ncwrappers-1\n')
        self.assertIn('duplicate host PKGNAME', self.run_export('--host-current', success=False))

    def test_host_current_rejects_a_relative_database(self):
        self.install_host_cycle()
        info, _host, _target = self.enable_host_db(self.host_names({}))
        payload = json.loads((self.pkgsrc / 'host-current.json').read_text())
        payload['vars']['PKG_INFO'] = str(info) + ' -K host-db'
        (self.pkgsrc / 'host-current.json').write_text(json.dumps(payload))
        self.assertIn('not absolute', self.run_export('--host-current', success=False))


if __name__ == '__main__':
    unittest.main()
