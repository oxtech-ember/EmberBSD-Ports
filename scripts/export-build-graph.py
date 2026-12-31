#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD; AI-assisted native metadata adapter.
"""Export a bounded pkgsrc dependency closure through native bmake metadata."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cross_build_paths import (MAKE_ASSIGNMENT, cargo_patch_inputs, add_makeconf_directory_roots,
                               MAKECONF_DIR_TOKEN, MAKECONF_PROFILE_TOKEN,
                               RELOCATABLE_MAKE_PATHS,
                               normalize_makefile, normalize_path,
                               normalize_search_path, package_makefile_text)
from native_package_current import native_package_names

VARIABLES = (
    'PKGNAME', 'PKGVERSION', 'MACHINE_GNU_PLATFORM', 'MACHINE_ARCH', 'USE_CROSS_COMPILE',
    'BOOTSTRAP_DEPENDS', 'TOOL_DEPENDS', 'BUILD_DEPENDS', 'DEPENDS',
    'TEST_DEPENDS', 'INDIRECT_BUILD_DEPENDS', 'INDIRECT_DEPENDS',
    'CROSSTARGETSETTINGS', 'PKGSRC_MAKE_ENV', '_PATH_ORIG',
    '.MAKE.MAKEFILES', 'PATCHDIR', 'FILESDIR', 'DISTINFO_FILE', 'PLIST_SRC', 'EMBERBSD_RECIPE_INPUTS',
    'EMBERBSD_CARGO_PATCH_INPUTS',
    'PKG_SKIP_REASON', 'PKG_FAIL_REASON', 'PKG_OPTIONS', 'DISTFILES', 'LOCALPATCHES',
    'CONFIGURE_ARGS', 'CONFIGURE_ENV', 'MAKE_ENV', 'CFLAGS', 'CXXFLAGS',
    'CPPFLAGS', 'LDFLAGS', 'EMBERBSD_TARGET_BUILD_DEPENDS',
)
DEPENDENCIES = {
    'BOOTSTRAP_DEPENDS': 'tool', 'TOOL_DEPENDS': 'tool',
    'BUILD_DEPENDS': 'build', 'DEPENDS': 'runtime', 'TEST_DEPENDS': 'test',
    'INDIRECT_BUILD_DEPENDS': 'build', 'INDIRECT_DEPENDS': 'runtime',
    'EMBERBSD_TARGET_BUILD_DEPENDS': 'build',
}
RESERVED_MAKE_VARIABLES = {
    '_EMBER_GRAPH_CLANG_DRIVER', '_EMBER_GRAPH_CLANG_VERSION', '_EMBER_GRAPH_CLANG_OBSERVED',
    'MAKECONF', 'USE_CROSS_COMPILE', 'MAKEFLAGS', 'MFLAGS', '.MAKEFLAGS',
    'MAKEFILE', 'MAKEOBJDIR', 'MAKEOBJDIRPREFIX', 'PKGNAME_REQD', '_MAKEVARS_MK',
    'EMBERBSD_NATIVE_TOOLSET_VERIFIED', 'EMBERBSD_KEY_QUERY',
}


class ExportError(ValueError):
    """The selected metadata cannot form an unambiguous graph."""


class InventoryQueryError(ExportError):
    """bmake did not complete its private variable inventory."""


def verified_native_toolset(value, source):
    """Accept only one-token native selection keys from bmake metadata."""
    if value and any(character.isspace() for character in value):
        raise ExportError('invalid EMBERBSD_NATIVE_TOOLSET_VERIFIED from ' + source)
    return value


def digest(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def assignments(value):
    result = {}
    for word in shlex.split(value):
        key, sep, item = word.partition('=')
        if not sep or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key):
            raise ExportError('unsupported native recursive assignment')
        if key in result and result[key] != item:
            raise ExportError('conflicting native recursive assignment: ' + key)
        result[key] = item
    return result


def make_variables(values, option='--make-variable'):
    """Parse repeatable, scalar bmake assignments (never make arguments)."""
    result = {}
    for value in values:
        key, sep, item = value.partition('=')
        if (not sep or not (re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key) or
                     re.fullmatch(r'PKG_OPTIONS\.[A-Za-z0-9][A-Za-z0-9_.-]*', key)) or
                key in RESERVED_MAKE_VARIABLES or key.startswith('TARGET_') or
                not item or not re.fullmatch(r'[A-Za-z0-9_./:+,@%+-]+', item)):
            raise ExportError('unsupported ' + option + ' assignment')
        if key in result:
            raise ExportError('duplicate ' + option + ': ' + key)
        result[key] = item
    return dict(sorted(result.items()))


def absolute_directory(value, label):
    if not value.startswith('/') or any(character.isspace() for character in value):
        raise ExportError(label + ' is not absolute')
    path = Path(value)
    if not path.is_dir():
        raise ExportError(label + ' is not a directory')
    return path.resolve()


def host_pkg_info_argv(command, host_db, target_db):
    """Require the frozen PKG_INFO to be an absolute executable and the host database."""
    try:
        words = shlex.split(command)
    except ValueError as error:
        raise ExportError('invalid PKG_INFO command') from error
    executable = Path(words[0]) if words else Path()
    if (not words or not words[0].startswith('/') or not executable.is_file()
            or not os.access(executable, os.X_OK)):
        raise ExportError('PKG_INFO executable is not an absolute executable')
    if words.count('-K') != 1:
        raise ExportError('PKG_INFO must select one host package database')
    index = words.index('-K')
    if index + 1 >= len(words):
        raise ExportError('PKG_INFO database is not absolute')
    selected = absolute_directory(words[index + 1], 'PKG_INFO database')
    host = absolute_directory(host_db, 'host package database')
    target = absolute_directory(target_db, 'target package database')
    if selected == target:
        raise ExportError('PKG_INFO database is the target package database')
    if selected != host:
        raise ExportError('PKG_INFO database is not the host package database')
    return words


class BoundClang:
    """Identify the selected SDK driver for the lifetime of one graph export."""

    def __init__(self, driver, manifest, program):
        self.driver = str(driver)
        self.files = (driver, manifest, program)
        self.initial = self.identities()
        self.versions = {}

    @staticmethod
    def signature(path):
        info = path.stat()
        return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)

    def identities(self):
        return tuple(self.signature(path) for path in self.files)

    def check(self):
        if self.identities() != self.initial:
            raise ExportError('selected compiler changed during graph export; retry')

    @classmethod
    def from_manifest(cls, manifest):
        if manifest.name != 'commands.json':
            return None
        manifest = manifest.absolute()
        driver = manifest.parent.parent / 'bin/clang'
        try:
            if not driver.samefile(manifest.parent / 'cc'):
                return None
            before = cls.signature(manifest)
            record = json.loads(manifest.read_bytes())
            if not isinstance(record, dict) or record.get('format') != 'emberbsd-compiler-binding':
                return None
            program = Path(record['commands']['cc'][0])
            if (not program.is_absolute() or not re.fullmatch(r'clang(?:-[0-9]+)?', program.name) or
                    not program.is_file()):
                return None
            binding = cls(driver, manifest, program)
            if before != binding.initial[1]:
                return None
            return binding
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            # The graph also accepts opaque toolchain inputs and external drivers.
            return None


class Exporter:
    def __init__(self, args, sha256_file):
        self.sha256_file = sha256_file
        self.args = args
        self.make_variables = make_variables(args.make_variable)
        self.native_make_variables = make_variables(
            getattr(args, 'native_make_variable', ()), '--native-make-variable')
        self.host_current = getattr(args, 'host_current', False)
        overlap = sorted(set(self.make_variables) & set(self.native_make_variables))
        if overlap:
            raise ExportError('conflicting --make-variable and --native-make-variable: ' + overlap[0])
        self.root = args.pkgsrc.resolve(strict=True)
        verify_head = bool(getattr(args, 'git', None) or getattr(args, 'export_patch', None))
        if verify_head:
            if not args.git or not args.export_patch:
                raise ExportError('supply both --git and --export-patch to verify the selected HEAD')
            directory = self.root.parent
            if self.root.name != 'pkgsrc':
                raise ExportError('HEAD verification requires a shared pkgsrc export receipt')
            validate = runpy.run_path(str(Path(__file__).with_name('pkgsrc-source-identity.py')))
            validate['hold_stage'](directory)
            if not (directory / 'pkgsrc-export.json').is_file():
                raise ExportError('HEAD verification requires a shared pkgsrc export receipt')
            stage = runpy.run_path(str(Path(__file__).with_name('pkgsrc-export-stage.py')))
            stage['verify'](directory, args.git, args.export_patch, args.sdk_source,
                            revision=args.revision)
        elif self.root.name == 'pkgsrc':
            receipt = self.root.parent / 'pkgsrc-export.json'
            if receipt.exists():
                from emberbsd_sdk.jsonio import read_json
                source = read_json(receipt)
                validate = runpy.run_path(str(Path(__file__).with_name('pkgsrc-source-identity.py')))
                validate['validate_shared_receipt'](source)
                if source['identity']['ports_commit'] != args.revision:
                    raise ExportError('graph revision differs from the shared pkgsrc export')
        self.makeconf = args.makeconf.resolve(strict=True)
        self.bmake = args.bmake.resolve(strict=True)
        self.pkg_admin = args.pkg_admin.resolve(strict=True)
        self.path_roots = self._path_roots()
        self.config_files = {self.makeconf}
        self.config_path_roots = self._config_path_roots()
        # Ambient compiler and make variables must not select another graph.
        self.environment = {key: os.environ[key] for key in
                            ('PATH', 'HOME', 'TMPDIR', 'SYSTEMROOT')
                            if key in os.environ}
        self.environment['LC_ALL'] = 'C'
        self.nodes = {}
        self.metadata = {}
        self.contexts = {}
        self.verified_target_paths = {}
        self.patterns = {}
        self.pending = []
        self.test_requirements = {}
        self.query_results = {}
        self.file_digests = {}
        self.clang = (BoundClang.from_manifest(args.toolchain_input)
                      if args.mode == 'cross' else None)
        self.match_results = {}
        self.host_argv = None
        self.host_names = None
        self.host_providers = {}
        self.using_installed = set()
        self.native_toolset_seed = None
        self.native_toolset_initialized = False

    def _path_roots(self):
        """Map source roots and exact input files, never arbitrary file parents."""
        candidates = (
            ('PKGSRC', getattr(self.args, 'pkgsrc', None)),
            ('SDK_SOURCE', getattr(self.args, 'sdk_source', None)),
            ('MAKECONF', getattr(self.args, 'makeconf', self.makeconf)),
            ('BMAKE', getattr(self.args, 'bmake', self.bmake)),
            ('PKG_ADMIN', getattr(self.args, 'pkg_admin', self.pkg_admin)),
            ('TOOLCHAIN_INPUT', getattr(self.args, 'toolchain_input', None)),
            ('BASE_INPUT', getattr(self.args, 'base_input', None)),
        )
        roots = {}
        for name, value in candidates:
            if value is None:
                continue
            path = Path(value).absolute()
            token = '@' + name + '@'
            roots[str(path)] = token
            resolved = Path(value).resolve()
            roots[str(resolved)] = token
        makeconf = str(Path(getattr(self.args, 'makeconf', self.makeconf)).absolute())
        add_makeconf_directory_roots(makeconf, roots)
        return roots

    def _config_path_roots(self):
        """Track exact paths from known build-path assignments in MAKECONF."""
        try:
            lines = self.makeconf.read_text(encoding='utf-8').splitlines()
        except (OSError, UnicodeDecodeError):
            return {}
        roots = {}
        for line in normalize_makefile('\n'.join(lines), {}):
            match = MAKE_ASSIGNMENT.match(line)
            if not match or match.group(1) not in RELOCATABLE_MAKE_PATHS:
                continue
            value = match.group(3).strip().strip('\"\'')
            if value.startswith('/'):
                token = '@' + match.group(1) + '@'
                roots[value] = token
                roots[str(Path(value).resolve())] = token
                if match.group(1).removeprefix('EMBERBSD_') in ('NATIVE_TOOLSET_MAKECONF', 'HOST_MAKECONF'):
                    self.config_files.add(Path(value).resolve())
        return roots

    def normalize_make_statements(self, text, roots, *, config_roots=None):
        """Normalize path-only assignments without masking unrelated paths."""
        return normalize_makefile(
            text, roots, config_roots=config_roots, relocatable_variables=RELOCATABLE_MAKE_PATHS,
            config_exclusions={'PATCHDIR', 'FILESDIR', 'DISTINFO_FILE',
                               'PLIST_SRC', 'LOCALPATCHES', 'EMBERBSD_RECIPE_INPUTS', 'EMBERBSD_CARGO_PATCH_INPUTS'})

    def normalized_text(self, value):
        """Normalize only known build roots embedded in a Make value."""
        return normalize_path(str(value), self.path_roots)

    def normalized_context_value(self, key, value):
        # These inherited locations are local to the invoking developer.
        # Keep explicit paths embedded in flags or recipe inputs significant.
        if key in ('HOME', 'TMPDIR') and value == self.environment.get(key) and os.path.isabs(value):
            return '@' + key + '@'
        if key in ('PATH', '_PATH_ORIG'):
            selected = {}
            for name, argument, resolved in (
                    ('BMAKE_BIN', getattr(self.args, 'bmake', self.bmake), self.bmake),
                    ('PKG_ADMIN_BIN', getattr(self.args, 'pkg_admin', self.pkg_admin), self.pkg_admin)):
                token = '@' + name + '@'
                selected[str(Path(argument).absolute().parent)] = token
                selected[str(resolved.parent)] = token
            roots = {**self.path_roots, **self.config_path_roots, **selected}
            ambient = self.environment.get('PATH', '').split(os.pathsep)
            return normalize_search_path(value, roots, keep=selected, ambient=ambient)
        return normalize_path(self.normalized_text(value), self.config_path_roots)

    def normalized_environment_assignments(self, value):
        """Normalize values that pkgsrc passes as recursive environment."""
        try:
            words = shlex.split(value)
        except ValueError:
            return self.normalized_text(value)
        result = []
        for word in words:
            key, sep, item = word.partition('=')
            result.append(key + '=' + self.normalized_context_value(key, item)
                          if sep else self.normalized_text(word))
        return ' '.join(result)

    def normalized_assignments(self, values):
        """Normalize path values and omit direct Make job-count controls."""
        result = {}
        for key, value in values.items():
            statements = normalize_makefile(key + '=' + value, self.path_roots)
            if not statements:
                continue
            if key == '.MAKEFLAGS':
                result[key] = statements[-1].partition('=')[2]
            else:
                result[key] = self.normalized_context_value(key, value)
        return result

    def normalized_make_digest(self, path):
        """Hash Make syntax without comments, blank lines, or relocatable roots."""
        # The normalization roots and MAKECONF files belong to this export.
        return self.file_digest(Path(path).resolve(strict=True), make=True)

    def _hash_makefile(self, path):
        raw = path.read_bytes()
        try:
            text = raw.decode('utf-8')
        except UnicodeDecodeError:
            return hashlib.sha256(raw).hexdigest()
        text = package_makefile_text(path, self.root, text)
        is_makeconf = path in self.config_files
        roots = self.path_roots
        normalized = '\n'.join(self.normalize_make_statements(
            text, roots, config_roots=self.config_path_roots if is_makeconf else None)).encode()
        return hashlib.sha256(normalized).hexdigest()

    def normalized_json_digest(self, path):
        """Hash structured receipts while retaining semantic values and flags."""
        raw = Path(path).read_bytes()
        try:
            value = json.loads(raw)
        except (UnicodeDecodeError, ValueError):
            return hashlib.sha256(raw).hexdigest()

        def normalize(item):
            if isinstance(item, str):
                return self.normalized_context_value('', item)
            if isinstance(item, list):
                return [normalize(value) for value in item]
            if isinstance(item, dict):
                return {key: normalize(value) for key, value in item.items()}
            return item

        return digest(canonical(normalize(value)))

    def run(self, command, *, inventory=None, **kwargs):
        completed = subprocess.run(command, text=True, capture_output=True,
                                   timeout=self.args.timeout, **kwargs)
        if completed.returncode:
            if inventory:
                # Raw bmake debug output can contain private MAKECONF values.
                raise InventoryQueryError(f'bmake variable inventory query failed: {inventory}, exit {completed.returncode}')
            raise ExportError('metadata command failed: ' + completed.stderr.strip()[:2000])
        return completed

    def package_path(self, path, parent=None):
        candidate = ((parent or self.root) / path).resolve(strict=True)
        relative = candidate.relative_to(self.root)
        if len(relative.parts) != 2 or not (candidate / 'Makefile').is_file():
            raise ExportError('expected an existing category/package path')
        return relative.as_posix()

    def query(self, package, cross, settings, environment, pattern):
        query_environment = dict(environment)
        query_environment.pop('EMBERBSD_NATIVE_TOOLSET_VERIFIED', None)
        for key in ('_EMBER_GRAPH_CLANG_DRIVER', '_EMBER_GRAPH_CLANG_VERSION', '_EMBER_GRAPH_CLANG_OBSERVED'):
            query_environment.pop(key, None)
        probe = self.clang if cross == 'yes' else None
        if probe:
            probe_context = (tuple(sorted(query_environment.items())), tuple(sorted(settings.items())))
            query_environment['_EMBER_GRAPH_CLANG_DRIVER'] = probe.driver
            if probe_context in probe.versions:
                query_environment['_EMBER_GRAPH_CLANG_VERSION'] = probe.versions[probe_context]
        native = self.native_toolset_seed
        if native:
            query_environment['EMBERBSD_NATIVE_TOOLSET_VERIFIED'] = native
        command = [str(self.bmake), '-C', str(self.root / package),
                   'MAKECONF=' + str(self.makeconf),
                   'USE_CROSS_COMPILE=' + cross, '_MAKEVARS_MK=defined',
                   # The input hash must not see the compiler cache of the profile.
                   'EMBERBSD_KEY_QUERY=yes']
        command += [key + '=' + value for key, value in self.make_variables.items()]
        # Native assignments stay off target queries. A Darwin SDK version that
        # satisfies a host compiler-rt guard must not enter NetBSD metadata.
        if cross == 'no':
            command += [key + '=' + value for key, value in self.native_make_variables.items()]
        command += [key + '=' + value for key, value in sorted(settings.items())]
        if pattern:
            command.append('PKGNAME_REQD=' + pattern)
        # pkgsrc's phony metadata goal keeps .TARGETS out of the default build phase.
        command.append('show-vars')
        queries = []
        variables = VARIABLES + (('PKGBASE',) if self.host_current and cross == 'no' else ()) + (
            'EMBERBSD_NATIVE_TOOLSET_VERIFIED',)
        if probe:
            variables += ('_EMBER_GRAPH_CLANG_OBSERVED', 'CCPATH', 'CLANG_VERSION')
        for variable in variables:
            queries += ['-V', '${' + variable + '}']
        # bmake has no GNU .VARIABLES inventory. Its native input graph lists
        # defined names. Query their expanded values separately through -V.
        role = 'target' if cross == 'yes' else 'native'
        completed = self.run(command + ['-dg1'] + queries, env=query_environment,
                             inventory=f'{package} ({role})')
        if '#*** Global Variables:' not in completed.stderr:
            raise ExportError('bmake did not report its native variable inventory')
        extra_trees = sorted(set(re.findall(
            r'^(FILESDIR\.[^\s=]+)[ \t]*=', completed.stderr, re.MULTILINE)))
        if any(not re.fullmatch(r'FILESDIR\.[A-Za-z0-9_.-]+', name) for name in extra_trees):
            raise ExportError('unsupported FILESDIR variable name in native metadata')
        values = completed.stdout.splitlines()
        if len(values) != len(variables):
            raise ExportError('unexpected bmake metadata line count for ' + package)
        result = dict(zip(variables, values))
        if probe:
            value = result.pop('_EMBER_GRAPH_CLANG_OBSERVED')
            driver = result.pop('CCPATH')
            version = result.pop('CLANG_VERSION')
            # clang.mk emits the observation only on a cold probe. Record the
            # same effective version on a cache hit for the bound driver.
            if (not value and driver == probe.driver and
                    '_EMBER_GRAPH_CLANG_VERSION' in query_environment):
                value = version
            if re.fullmatch(r'[0-9]+(?:\.[0-9]+)+(?:[-+][A-Za-z0-9_.-]+)?', value):
                result['_EMBER_GRAPH_CLANG_OBSERVED'] = value
                if probe.versions.setdefault(probe_context, value) != value:
                    raise ExportError('selected compiler changed during graph export; retry')
        verified = result.pop('EMBERBSD_NATIVE_TOOLSET_VERIFIED')
        verified = verified_native_toolset(verified, 'bmake metadata')
        result['_VERIFIED_NATIVE_TOOLSET'] = verified
        if verified:
            query_environment['EMBERBSD_NATIVE_TOOLSET_VERIFIED'] = verified
        else:
            query_environment.pop('EMBERBSD_NATIVE_TOOLSET_VERIFIED', None)
        if extra_trees:
            queries = []
            for variable in extra_trees:
                queries += ['-V', '${' + variable + '}']
            values = self.run(command + queries, env=query_environment).stdout.splitlines()
            if len(values) != len(extra_trees):
                raise ExportError('unexpected bmake FILESDIR line count for ' + package)
            result.update(zip(extra_trees, values))
        if not result['PKGNAME'] or not result['PKGVERSION']:
            raise ExportError('missing package identity: ' + package)
        if result['USE_CROSS_COMPILE'].lower() != cross:
            raise ExportError('MAKECONF did not preserve the selected cross role')
        if result['PKG_SKIP_REASON'] or result['PKG_FAIL_REASON']:
            raise ExportError('pkgsrc rejected ' + package + ': ' +
                              result['PKG_SKIP_REASON'] + result['PKG_FAIL_REASON'])
        return result

    def pattern_matches(self, pattern, name):
        key = (pattern, name)
        if key in self.match_results:
            return self.match_results[key]
        completed = subprocess.run([str(self.pkg_admin), 'pmatch', pattern, name],
                                   env=self.environment, text=True,
                                   capture_output=True, timeout=self.args.timeout)
        if completed.returncode not in (0, 1):
            raise ExportError('pkg_admin pmatch failed with status ' + str(completed.returncode))
        self.match_results[key] = completed.returncode == 0
        return self.match_results[key]

    def matches(self, pattern, name):
        if not self.pattern_matches(pattern, name):
            raise ExportError('native pkg_admin rejected dependency ' +
                              pattern + ' for ' + name)

    def file_digest(self, path, *, make=False):
        path = Path(path)
        info = path.lstat()
        identity = (info.st_dev, info.st_ino, info.st_mode, info.st_size,
                    info.st_mtime_ns, info.st_ctime_ns)
        key = (path, make)
        cached = self.file_digests.get(key)
        if cached is None or cached[0] != identity:
            cached = (identity, self._hash_makefile(path) if make else self.sha256_file(path))
            self.file_digests[key] = cached
        return cached[1]

    def inputs(self, package, metadata):
        directory = self.root / package
        logical_names = {}
        missing = []
        # bmake can include a profile fragment with any file extension.
        loaded = {(directory / value).resolve(strict=True)
                  for value in shlex.split(metadata['.MAKE.MAKEFILES'])}
        paths = loaded.copy()
        cargo, patches, _ = cargo_patch_inputs(directory, metadata)
        paths.update(patches)
        if not loaded:
            raise ExportError('bmake did not report loaded makefiles')
        for path in directory.iterdir():
            if path.is_file():
                paths.add(path.resolve(strict=True))
        for variable in ('DISTINFO_FILE', 'PLIST_SRC', 'EMBERBSD_RECIPE_INPUTS'):
            for value in shlex.split(metadata.get(variable, '')):
                path = (directory / value).resolve()
                if path.is_file():
                    paths.add(path)
                else:
                    missing.append(variable + ':' + value)
        trees = ['PATCHDIR', 'FILESDIR', 'LOCALPATCHES']
        trees += sorted(name for name in metadata if name.startswith('FILESDIR.'))
        for variable in trees:
            value = metadata[variable]
            if variable == 'LOCALPATCHES' and value:
                value = str(Path(value) / package)
            if not value:
                continue
            tree = (directory / value).resolve()
            if tree.is_dir():
                for path in tree.rglob('*'):
                    if path.is_symlink() and path.is_dir():
                        raise ExportError('directory symlink in package inputs')
                    if path.is_file():
                        resolved = path.resolve(strict=True)
                        paths.add(resolved)
                        logical_names.setdefault(resolved, set()).add(
                            variable + '/' + path.relative_to(tree).as_posix())
        records = []
        for path in sorted(paths):
            make_input = (path in loaded or path.name in ('Makefile', 'mk.conf') or
                          path.suffix == '.mk' or path.name.endswith('.mk.conf'))
            checksum = self.normalized_make_digest(path) if make_input else self.file_digest(path)
            try:
                name = path.relative_to(self.root).as_posix()
            except ValueError:
                # Keep relative names for profile fragments. Hide other external paths.
                portable = self.normalized_text(path)
                if path in loaded and portable.startswith(
                        (MAKECONF_DIR_TOKEN + '/', MAKECONF_PROFILE_TOKEN + '/')):
                    name = 'external:' + portable
                else:
                    name = 'external:' + checksum
            records.append([name, checksum])
            for logical in sorted(logical_names.get(path, ())):
                records.append([logical, checksum])
        # PKGBASE selects an installed provider. Its resolved identity is already
        # bound to the node and moving the query must preserve existing locks.
        inputs = {'cargo_patches': cargo} if cargo else {}
        for key, value in metadata.items():
            if key in ('PKGBASE', 'EMBERBSD_RECIPE_INPUTS', 'EMBERBSD_CARGO_PATCH_INPUTS') or (key == 'EMBERBSD_TARGET_BUILD_DEPENDS' and not value):
                continue
            if (key in ('PATCHDIR', 'FILESDIR', 'DISTINFO_FILE', 'PLIST_SRC', 'LOCALPATCHES') or
                    key.startswith('FILESDIR.')):
                inputs[key] = self.normalized_text(value)
            elif key in ('PKGSRC_MAKE_ENV', 'MAKE_ENV', 'CONFIGURE_ENV'):
                inputs[key] = self.normalized_environment_assignments(value)
            else:
                inputs[key] = self.normalized_context_value(key, value)
        return digest(canonical({'files': sorted(records), 'missing': sorted(missing), 'metadata': inputs}))

    def visit(self, package, cross, settings, environment, pattern=None):
        identity = self.node_identity(package, cross, settings)
        context = self.query_context(cross, settings, environment)
        if identity in self.nodes:
            previous = self.contexts[identity]
            path_changed = previous != context
            self.check_recursive_context(identity, previous, context)
            if pattern:
                self.matches(pattern, self.metadata[identity]['PKGNAME'])
            new_pattern = pattern and pattern not in self.patterns[identity]
            paths = self.verified_target_paths.get(identity)
            if path_changed and paths is None:
                paths = {previous[2]['PATH']: self.patterns[identity].copy()}
            new_request = paths is not None and pattern not in paths.get(environment['PATH'], ())
            if new_request or new_pattern:
                candidate = self.query_result(package, cross, settings, environment, pattern)
                if (candidate != self.metadata[identity] or
                        self.inputs(package, candidate) != self.nodes[identity]['input_sha256']):
                    raise ExportError('conflicting package variants for ' + identity)
                if new_request:
                    if not candidate['_PATH_ORIG']:
                        raise ExportError('target did not select a recursive PATH for ' + identity)
                    paths.setdefault(environment['PATH'], set()).add(pattern)
                    self.verified_target_paths[identity] = paths
                if new_pattern:
                    self.patterns[identity].add(pattern)
                    if identity in self.using_installed and not self.pattern_matches(
                            pattern, self.host_providers[identity][0]):
                        self.using_installed.remove(identity)
                        self.pending.append((identity, package, cross, settings, environment, candidate))
            return identity
        if len(self.nodes) >= self.args.max_nodes:
            raise ExportError('dependency closure exceeds --max-nodes')
        metadata = self.query_result(package, cross, settings, environment, pattern)
        if pattern:
            self.matches(pattern, metadata['PKGNAME'])
        expected_arch = {'amd64': 'x86_64'}.get(self.args.target, self.args.target)
        if (cross == 'yes' or self.args.mode == 'native') and metadata['MACHINE_ARCH'] != expected_arch:
            raise ExportError('target architecture differs from native bmake metadata')
        if cross == 'yes' and metadata['MACHINE_GNU_PLATFORM'] != self.args.triplet:
            raise ExportError('target triplet differs from native bmake metadata')
        if cross == 'no' and self.args.mode == 'native' and metadata['MACHINE_GNU_PLATFORM'] != self.args.triplet:
            raise ExportError('native triplet differs from native bmake metadata')
        node = {'id': identity, 'version': metadata['PKGVERSION'],
                'input_sha256': self.inputs(package, metadata), 'dependencies': []}
        self.nodes[identity] = node
        self.metadata[identity] = metadata
        self.contexts[identity] = context
        self.patterns[identity] = {pattern} if pattern else set()
        # Queue traversal instead of Python recursion for large source closures.
        self.pending.append((identity, package, cross, settings, environment, metadata))
        return identity

    def node_identity(self, package, cross, settings):
        role = 'target' if cross == 'yes' else 'host'
        identity = role + ':' + package
        settings = self.normalized_assignments(settings)
        if settings:
            identity += '@' + digest(canonical(settings))[:16]
        return identity

    def query_context(self, cross, settings, environment):
        settings = self.normalized_assignments(settings)
        environment = self.normalized_assignments(environment)
        make_variables = self.normalized_assignments(self.make_variables)
        context = [cross, settings, environment, make_variables]
        if cross == 'no' and self.native_make_variables:
            context.append(self.normalized_assignments(self.native_make_variables))
        return context

    @staticmethod
    def check_recursive_context(identity, previous, current):
        if previous == current:
            return
        # A target may select a fixed SDK PATH in its own make configuration.
        # visit() must prove that re-querying it under both parent paths gives
        # identical effective metadata and recipe inputs before merging it.
        if previous[0] == current[0] == 'yes' and previous[1] == current[1] and previous[3:] == current[3:]:
            old, new = previous[2], current[2]
            if ('PATH' in old and 'PATH' in new and
                    old | {'PATH': new['PATH']} == new):
                return
        raise ExportError('conflicting recursive contexts for ' + identity)

    def query_key(self, package, cross, settings, environment, pattern):
        native = tuple(self.native_make_variables.items()) if cross == 'no' else ()
        return (package, cross, tuple(sorted(settings.items())), tuple(sorted(environment.items())),
                tuple(self.make_variables.items()), native, pattern)

    def query_result(self, package, cross, settings, environment, pattern):
        key = self.query_key(package, cross, settings, environment, pattern)
        if key not in self.query_results:
            metadata = self.query(package, cross, settings, environment, pattern)
            self.accept_native_toolset(metadata)
            return metadata
        return self.query_results[key]

    def dependency_requests(self, parent):
        identity, package, cross, settings, environment, metadata = parent
        recursive_env = dict(environment)
        recursive_env.update(assignments(metadata['PKGSRC_MAKE_ENV']))
        recursive_env['PATH'] = metadata['_PATH_ORIG']
        for key in list(recursive_env):
            if key in ('MAKEFLAGS', '_PKGSRC_BARRIER', 'PKGNAME_REQD', 'MAKECONF') or key.startswith('TARGET_'):
                recursive_env.pop(key)
        # A current host package keeps the packages it still provides. Its own
        # build tools are not part of this graph; cross-bulk does not schedule them.
        current = self.host_node_is_current(identity, cross, metadata)
        children = []
        for variable, kind in DEPENDENCIES.items():
            if current and variable not in ('DEPENDS', 'TEST_DEPENDS'):
                continue
            if self.args.dependency_phase == 'runtime' and kind != 'runtime':
                continue
            for dependency in sorted(set(shlex.split(metadata[variable]))):
                pattern, sep, path = dependency.partition(':')
                if not sep or not pattern or not path:
                    raise ExportError('invalid native dependency entry')
                child = self.package_path(path, self.root / package)
                if kind == 'test' and self.args.dependency_phase == 'build':
                    self.test_requirements[identity, child, pattern] = {
                        'owner': identity, 'role': 'target' if cross == 'yes' else 'host',
                        'package_path': child, 'pattern': pattern}
                    continue
                if current and kind == 'test':
                    continue
                child_cross = 'no' if kind == 'tool' else cross
                if variable == 'EMBERBSD_TARGET_BUILD_DEPENDS':
                    child_cross = 'yes'
                # Follow pkgformat/pkg/depends.mk, including TEST_DEPENDS.
                child_settings = assignments(metadata['CROSSTARGETSETTINGS']) if kind == 'tool' and cross == 'yes' else {}
                if any(not key.startswith('TARGET_') for key in child_settings):
                    raise ExportError('unexpected CROSSTARGETSETTINGS key')
                children.append(((child, child_cross, child_settings, recursive_env, pattern), kind))
        return children

    def merge_children(self, identity, children):
        edges = {}
        for request, kind in children:
            child_id = self.visit(*request)
            edges.setdefault((child_id, kind), set()).add(request[-1])
        self.nodes[identity]['dependencies'] = [
            {'id': child, 'kind': kind, 'patterns': sorted(patterns)}
            for (child, kind), patterns in sorted(edges.items())]

    def prefetch(self, requests):
        """Run all unseen exact metadata requests for one deterministic frontier."""
        unique = []
        pending_contexts = {}
        queued_keys = set()
        for request in requests:
            package, cross, settings, environment, pattern = request
            identity = self.node_identity(package, cross, settings)
            context = self.query_context(cross, settings, environment)
            if identity in self.contexts:
                self.check_recursive_context(identity, self.contexts[identity], context)
            else:
                if identity in pending_contexts:
                    self.check_recursive_context(identity, pending_contexts[identity], context)
                pending_contexts.setdefault(identity, context)
                if len(self.nodes) + len(pending_contexts) > self.args.max_nodes:
                    raise ExportError('dependency closure exceeds --max-nodes')
            key = self.query_key(package, cross, settings, environment, pattern)
            if key not in self.query_results and key not in queued_keys:
                queued_keys.add(key)
                unique.append(request)
        if not unique:
            return
        # Get the verified selection from the first required metadata query
        # for each context. Later queries reuse that bmake-produced key.
        if not self.native_toolset_initialized:
            first, *remaining = unique
            metadata = self.query(*first)
            self.accept_native_toolset(metadata)
            self.query_results[self.query_key(*first)] = metadata
        else:
            remaining = unique
        if self.args.jobs == 1:
            results = [self.query(*request) for request in remaining]
        elif not remaining:
            results = []
        else:
            results = []
            retries = []
            with ThreadPoolExecutor(max_workers=min(self.args.jobs, len(remaining))) as pool:
                futures = [pool.submit(self.query, *request) for request in remaining]
                try:
                    # Keep completed queries while other bmake processes recover.
                    for index, future in enumerate(futures):
                        try:
                            results.append(future.result())
                        except (subprocess.TimeoutExpired, InventoryQueryError):
                            results.append(None)
                            retries.append(index)
                except BaseException:
                    for future in futures:
                        future.cancel()
                    raise
            for index in retries:
                results[index] = self.query(*remaining[index])
        for request, metadata in zip(remaining, results):
            self.accept_native_toolset(metadata)
            self.query_results[self.query_key(*request)] = metadata

    def parallel_frontier(self):
        roots = [self.package_path(root) for root in sorted(set(self.args.root))]
        root_requests = [(package, 'yes' if self.args.mode == 'cross' else 'no', {},
                          self.environment, None) for package in roots]
        self.prefetch(root_requests)
        for request in root_requests:
            self.visit(*request)

        while self.pending:
            frontier, self.pending = self.pending, []
            plans = []
            requests = []
            for parent in frontier:
                identity = parent[0]
                children = self.dependency_requests(parent)
                plans.append((identity, children))
                requests.extend(request for request, _ in children)
            self.prefetch(requests)
            for identity, children in plans:
                self.merge_children(identity, children)

    def frozen_show_var(self, variable, *, native=None, cross=None):
        command = [str(self.bmake), '-C', str(self.root / 'pkgtools/pkg_install'),
                   'MAKECONF=' + str(self.makeconf), '_MAKEVARS_MK=defined']
        command += [key + '=' + value for key, value in self.make_variables.items()]
        if cross is not None:
            command.append('USE_CROSS_COMPILE=' + cross)
        if cross == 'no':
            command += [key + '=' + value for key, value in self.native_make_variables.items()]
        command += ['show-var', 'VARNAME=' + variable]
        query_environment = dict(self.environment)
        query_environment.pop('EMBERBSD_NATIVE_TOOLSET_VERIFIED', None)
        if native:
            query_environment['EMBERBSD_NATIVE_TOOLSET_VERIFIED'] = native
        lines = self.run(command, env=query_environment).stdout.splitlines()
        if len(lines) != 1 or lines[0] == '':
            raise ExportError('invalid ' + variable + ' from frozen MAKECONF')
        return lines[0]

    def accept_native_toolset(self, metadata):
        verified = metadata.pop('_VERIFIED_NATIVE_TOOLSET')
        self.native_toolset_initialized = True
        if verified:
            self.native_toolset_seed = verified

    def discover_host_pkg_info(self):
        native = self.frozen_show_var('EMBERBSD_NATIVE_TOOLSET_VERIFIED')
        native = verified_native_toolset(native, 'frozen MAKECONF')
        self.native_toolset_seed = native
        self.native_toolset_initialized = True
        info = self.frozen_show_var('PKG_INFO', native=native, cross='no')
        host_db = self.frozen_show_var('_HOST_PKG_DBDIR', native=native, cross='no')
        target_db = self.frozen_show_var('_PKG_DBDIR', native=native)
        return host_pkg_info_argv(info, host_db, target_db)

    def host_pkgnames(self):
        # -Q reads +BUILD_INFO. A registered package need not have a PKGNAME
        # field there. Match the actual registry names used by the node query.
        completed = subprocess.run([*self.host_argv, '-e', '*'], env=self.environment,
                                   text=True, capture_output=True, timeout=self.args.timeout)
        if completed.returncode == 1 and not completed.stdout and not completed.stderr:
            # pkg_info also reports "no matches" for an inaccessible database.
            database = self.host_argv[self.host_argv.index('-K') + 1]
            with os.scandir(database):
                return ()
        if completed.returncode or not completed.stdout:
            raise ExportError('cannot list installed host packages: ' + completed.stderr.strip()[:2000])
        names = completed.stdout.splitlines()
        if any(not name or any(character.isspace() for character in name) for name in names):
            raise ExportError('invalid host PKGNAME listing')
        if len(names) != len(set(names)):
            raise ExportError('duplicate host PKGNAME')
        return tuple(sorted(names))

    def host_node_is_current(self, identity, cross, metadata):
        if not self.host_current or cross != 'no':
            return False
        if identity not in self.host_providers:
            base = metadata['PKGBASE']
            if not base or any(character.isspace() for character in base):
                raise ExportError('missing PKGBASE for ' + identity)
            try:
                names = native_package_names(self.host_argv, base, metadata['PKGNAME'],
                                             env=self.environment, timeout=self.args.timeout)
            except RuntimeError as error:
                raise ExportError(str(error)) from error
            if any(name not in self.host_names for name in names):
                raise ExportError('host package database changed during export')
            self.host_providers[identity] = names
        names = self.host_providers[identity]
        if len(names) != 1 or not all(self.pattern_matches(pattern, names[0])
                                      for pattern in sorted(self.patterns[identity])):
            return False
        self.using_installed.add(identity)
        return True

    def export(self):
        if self.host_current:
            self.host_argv = self.discover_host_pkg_info()
            self.host_names = self.host_pkgnames()
        if self.args.jobs > 1:
            self.parallel_frontier()
        else:
            for root in sorted(set(self.args.root)):
                self.visit(self.package_path(root),
                           'yes' if self.args.mode == 'cross' else 'no', {}, self.environment)
            while self.pending:
                parent = self.pending.pop(0)
                self.merge_children(parent[0], self.dependency_requests(parent))
        if self.host_argv is not None and self.host_pkgnames() != self.host_names:
            raise ExportError('host package database changed during export')
        for identity, node in self.nodes.items():
            inputs = {'inputs': node['input_sha256'], 'query_context': self.contexts[identity]}
            if identity in self.verified_target_paths:
                # The earlier of two parents can differ between serial and parallel traversal.
                # Bind all proven inputs in a stable order without choosing one parent's PATH.
                paths = self.verified_target_paths[identity]
                role, settings, environment, *rest = self.contexts[identity]
                inputs['query_context'] = [role, settings, environment | {'PATH': sorted(paths)}, *rest]
            if identity in self.using_installed:
                inputs['host-provider'] = self.host_providers[identity][0]
            node['input_sha256'] = digest(canonical(inputs))
        shared = {'makeconf': self.normalized_make_digest(self.makeconf), 'bmake': self.file_digest(self.bmake),
                  'pkg_admin': self.file_digest(self.pkg_admin),
                  'dependency-phase': digest(self.args.dependency_phase.encode()),
                  'make-variables': digest(canonical(self.normalized_assignments(self.make_variables))),
                  'environment': digest(canonical(self.normalized_assignments(self.environment)))}
        if self.native_make_variables:
            shared['native-make-variables'] = digest(canonical(
                self.normalized_assignments(self.native_make_variables)))
        if self.host_argv is not None:
            for helper in ('native-package-current.sh', 'native_package_current.py'):
                shared[helper] = self.file_digest(Path(__file__).with_name(helper))
            # Discovery already checked the executable and the selected host
            # database. Bind the program below and the selected providers in
            # their nodes. Preserve every other argument.
            argv = list(self.host_argv)
            argv[0] = '@HOST_PKG_INFO@'
            argv[argv.index('-K') + 1] = '@HOST_PKG_DBDIR@'
            shared['host-pkg-info-argv'] = digest(canonical(argv))
            shared['host-pkg-info-binary'] = self.file_digest(self.host_argv[0])
        for item in self.args.shared_input:
            name, sep, path = item.partition('=')
            if not sep or not re.fullmatch(r'[a-zA-Z0-9_.-]+', name) or name in shared:
                raise ExportError('invalid or duplicate --shared-input name')
            shared[name] = self.file_digest(path)
        if self.clang and self.clang.versions:
            self.clang.check()
            # An additional consumer of the same compiler must not invalidate
            # other nodes. Each node records the version in its own metadata.
            shared['compiler-versions'] = digest(canonical(sorted(set(self.clang.versions.values()))))
        def summary(variables):
            return ', '.join(key + '=' + value for key, value in variables.items()) or 'none'
        source = ('pkgsrc native metadata (' + self.args.mode +
                  '; dependency phase ' + self.args.dependency_phase +
                  '; make variables: ' + summary(self.make_variables))
        if self.native_make_variables:
            source += '; native make variables: ' + summary(self.native_make_variables)
        if self.host_current:
            source += '; host current package database'
        return {'schema': 'ports-graph-v1',
                'context': {'target': self.args.target, 'triplet': self.args.triplet,
                            'toolchain_sha256': self.normalized_json_digest(self.args.toolchain_input),
                            'base_sha256': self.normalized_json_digest(self.args.base_input),
                            'shared_inputs': shared},
                'provenance': {'source': source + ')',
                               'revision': self.args.revision},
                'nodes': [self.nodes[key] for key in sorted(self.nodes)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sdk-source', 'pkgsrc', 'makeconf', 'bmake', 'pkg-admin', 'toolchain-input', 'base-input'):
        parser.add_argument('--' + name, required=True, type=Path)
    for name in ('target', 'triplet', 'revision'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--git', help='absolute Git executable to verify a reused export against HEAD')
    parser.add_argument('--export-patch', help='absolute patch executable used to create the export')
    parser.add_argument('--mode', choices=('cross', 'native'), default='cross')
    parser.add_argument('--dependency-phase', choices=('all', 'build', 'runtime'), default='all',
                        help='build records tests separately; runtime exports only installed dependencies')
    parser.add_argument('--test-requirements-output', type=Path,
                        help='mandatory pending TEST_DEPENDS inventory for the build phase')
    parser.add_argument('--diagnostic-graph', type=Path,
                        help='write the raw graph here only if SDK locking fails')
    parser.add_argument('--root', action='append', required=True, help='category/package; repeat for each root')
    parser.add_argument('--shared-input', action='append', default=[], metavar='NAME=FILE')
    parser.add_argument('--make-variable', action='append', default=[], metavar='NAME=VALUE',
                        help='repeatable scalar bmake assignment for every query; does not accept targets or make flags')
    parser.add_argument('--native-make-variable', action='append', default=[], metavar='NAME=VALUE',
                        help='repeatable scalar assignment for native role queries only, including their native dependencies')
    parser.add_argument('--host-current', action='store_true',
                        help='ask the frozen MAKECONF host pkg_info which native packages are current')
    parser.add_argument('--max-nodes', type=int, default=1000)
    parser.add_argument('--jobs', type=int,
                        help='maximum concurrent bmake metadata queries (default: available CPUs)')
    parser.add_argument('--timeout', type=int, default=120, help='seconds per metadata command')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.max_nodes < 1 or (args.jobs is not None and args.jobs < 1) or args.timeout < 1:
            raise ExportError('limits must be positive')
        if (args.dependency_phase == 'build') != bool(args.test_requirements_output):
            raise ExportError('build phase requires --test-requirements-output; other phases forbid it')
        outputs = [args.output] + ([args.test_requirements_output] if args.test_requirements_output else [])
        if args.diagnostic_graph:
            outputs.append(args.diagnostic_graph)
        if len({path.resolve() for path in outputs}) != len(outputs):
            raise ExportError('output paths must be distinct')
        if any(path.exists() or path.is_symlink() for path in outputs):
            raise ExportError('output paths must not exist')
        sdk_source = args.sdk_source.resolve(strict=True) / 'src'
        if not (sdk_source / 'emberbsd_sdk' / 'ports_plan.py').is_file():
            raise ExportError('--sdk-source must contain the SDK Ports planner')
        sys.path.insert(0, str(sdk_source))
        from emberbsd_sdk import ports_plan as sdk
        from emberbsd_sdk import jobserver
        from emberbsd_sdk.cpu_capacity import resolve_jobs
        from emberbsd_sdk.errors import SDKError
        from emberbsd_sdk.inventory import sha256_file
        from emberbsd_sdk.jsonio import json_bytes, write_json
        if getattr(sdk, 'PORTS_PLAN_API', None) != 1:
            raise ExportError('unsupported SDK PORTS_PLAN_API; expected 1')
        try:
            args.jobs = resolve_jobs(args.jobs)
            with jobserver.slots(os.environ.get('MAKEFLAGS'), args.jobs) as active_jobs:
                args.jobs = active_jobs
                exporter = Exporter(args, sha256_file)
                graph = exporter.export()
            try:
                sdk.lock_graph(graph)
            except SDKError:
                if args.diagnostic_graph:
                    write_json(str(args.diagnostic_graph), graph, exclusive=True)
                raise
            if len(json_bytes(graph)) > sdk.PORTS_JSON_LIMIT:
                raise ExportError('graph exceeds the SDK JSON size limit')
            if args.test_requirements_output:
                inventory = {'schema': 'ports-test-requirements-v1', 'phase': 'build',
                             'graph_sha256': digest(json_bytes(graph)),
                             'status': 'test-depends-and-tests-pending',
                             'requirements': sorted(exporter.test_requirements.values(),
                                 key=lambda row: (row['owner'], row['package_path'], row['pattern']))}
                if len(json_bytes(inventory)) > sdk.PORTS_JSON_LIMIT:
                    raise ExportError('test requirements exceed the SDK JSON size limit')
                write_json(str(args.test_requirements_output), inventory, exclusive=True)
            write_json(str(args.output), graph, exclusive=True)
        except SDKError as error:
            raise ExportError(str(error)) from error
    except (OSError, ValueError, ImportError, subprocess.SubprocessError) as error:
        parser.exit(1, 'export-build-graph: ' + str(error) + '\n')


if __name__ == '__main__':
    main()
