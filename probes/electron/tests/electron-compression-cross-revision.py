#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check the platform-specific package revisions of common compression libraries."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

owner = Path(__file__).resolve().parents[3] / 'pkgsrc/devel/electron44/files/build-electron.py'
spec = importlib.util.spec_from_file_location('electron', owner)
electron = importlib.util.module_from_spec(spec)
spec.loader.exec_module(electron)

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--sdk-source', type=Path, required=True)
args = parser.parse_args()
sys.path.insert(0, str(args.sdk_source.resolve() / 'src'))
from emberbsd_sdk import paths

with TemporaryDirectory() as temp:
    root = Path(temp).resolve()
    host_prefix = root / 'darwin'
    sysroot = root / 'netbsd'
    target_prefix = sysroot / 'usr/pkg'
    export = root / 'pkgsrc'
    work = root / 'buildlink'
    work.mkdir()
    inputs = {}
    catalog = {'recipes': {}}
    hosts, targets = {}, {}
    for name, host_revision, target_revision, modules in (
            ('brotli-1.2.1', '', 'nb1', ('libbrotlicommon', 'libbrotlidec', 'libbrotlienc')),
            ('zstd-1.5.7', 'nb2', 'nb3', ('libzstd',))):
        package_base = name.split('-')[0]
        pkgpath = 'archivers/' + package_base
        recipe = export / pkgpath
        (recipe / 'patches').mkdir(parents=True)
        (recipe / 'distinfo').write_text('checked upstream archive')
        (recipe / 'patches/patch-portability').write_text('shared patch')
        source = electron.recipe_source_metadata(recipe)
        catalog['recipes'][pkgpath] = source
        build_version = f"{pkgpath}/distinfo: {source['distinfo']}\n" + ''.join(
            f'{pkgpath}/patches/{filename}: {digest}\n' for filename, digest in source['patches'].items())
        for prefix, os_name, arch, version, registered in (
                (host_prefix, 'Darwin', 'aarch64', name + host_revision, hosts),
                (target_prefix, 'NetBSD', 'x86_64', name + target_revision, targets)):
            package = prefix / 'pkgdb' / version
            package.mkdir(parents=True)
            registered[pkgpath] = [package]
            (package / '+BUILD_INFO').write_text(f'OPSYS={os_name}\nMACHINE_ARCH={arch}\n')
            (package / '+BUILD_VERSION').write_text(build_version)
            entries = []
            for module in modules:
                lib = prefix / 'lib' / (module + ('.1.dylib' if os_name == 'Darwin' else '.so.1'))
                lib.parent.mkdir(exist_ok=True)
                lib.touch()
                entries += [str(lib.relative_to(prefix)), f'lib/pkgconfig/{module}.pc']
                inputs[str(host_prefix / 'lib/pkgconfig' / (module + '.pc'))] = {}
            if package_base == 'brotli' and os_name == 'Darwin':
                tool = host_prefix / 'bin/brotli'
                tool.parent.mkdir()
                tool.write_bytes(b'brotli')
                digest = hashlib.md5(b'brotli', usedforsecurity=False).hexdigest()
                entries += ['bin/brotli', '@comment MD5:' + digest]
            (package / '+CONTENTS').write_text('\n'.join(entries))

    (work / 'selection.json').write_text(json.dumps({'identity': {'inputs': inputs}}))
    options = SimpleNamespace(host_prefix=host_prefix, sysroot=sysroot, target='amd64',
                              host_buildlink_pkgsrc=export, _common_native_packages=hosts,
                              _common_target_packages=targets)
    native = SimpleNamespace(host={'os': 'Darwin', 'cpu': 'arm64'}, path='/selected',
                             tool=lambda name: '/selected/' + name)
    def read_macho(lib, host):
        assert host == {'cpu': 'arm64'}
        return {'filetype': 6, 'dylib_version': {'compatibility': 1 << 16},
                'install_name': '@rpath/' + Path(lib).name}

    def read_elf(lib, machine):
        assert machine == 62
        return {'type': 3, 'soname': Path(lib).name}

    sdk = {
        'paths': paths,
        'targets': SimpleNamespace(target_definition=lambda name: {'arch': 'x86_64', 'elf': 62}),
        'darwin_runtime': SimpleNamespace(read_macho_runtime=read_macho),
        'elf': SimpleNamespace(read_elf_dynamic=read_elf),
        'process': SimpleNamespace(capture=lambda command, env: SimpleNamespace(stdout=b'1.2.1\n1.2.1\n1.5.7\n')),
        'host_prefix': SimpleNamespace(validate_host_executable=lambda *args, **kwargs: None),
    }

    def select():
        return electron.common_compression(options, sdk, native,
            {'EMBERBSD_ELECTRON_HOST_BUILDLINK_WORK': str(work)}, work)

    def reject(expected):
        try:
            select()
        except ValueError as error:
            assert expected in str(error), str(error)
        else:
            raise AssertionError('unexpectedly accepted: ' + expected)

    with patch.object(electron, 'compression_recipe_catalog', return_value=catalog), \
            patch.object(electron, 'native_tool_inputs', return_value=[]):
        assert select()['emberbsd_brotli_native_tool'] == str(tool)
        stage = root / 'native-stage'
        staged_prefix = stage / host_prefix.relative_to('/')
        staged_inputs = {}
        for source_path in inputs:
            original_pc = Path(source_path)
            entry = original_pc.relative_to(host_prefix)
            staged_pc = staged_prefix / entry
            link = work / entry
            for path in (original_pc, staged_pc, link):
                path.parent.mkdir(parents=True, exist_ok=True)
            original_pc.write_text(entry.name)
            staged_pc.write_bytes(original_pc.read_bytes())
            link.symlink_to(staged_pc)
            staged_inputs[str(staged_pc)] = {}
        options.host_buildlink_stage_root = stage
        (work / 'selection.json').write_text(json.dumps({'identity': {'inputs': staged_inputs}}))
        assert select()['emberbsd_brotli_native_tool'] == str(tool)
        staged_pc.write_text('different pkg-config bytes')
        reject('native compression stage differs from the installed package')
        del options.host_buildlink_stage_root
        (work / 'selection.json').write_text(json.dumps({'identity': {'inputs': inputs}}))
        pkgpath = 'archivers/brotli'
        current = targets[pkgpath][0]
        different_version = current.with_name('brotli-1.2.2nb1')
        current.rename(different_version)
        targets[pkgpath] = [different_version]
        reject('common compression package mismatch')
        different_version.rename(current)
        targets[pkgpath] = [current]
        for key, expected in (('distinfo', 'selected package distinfo differs'),
                              ('patches/patch-portability', 'selected package patch inventory differs')):
            build_version = current / '+BUILD_VERSION'
            original = build_version.read_text()
            build_version.write_text('\n'.join(
                line.split(': ')[0] + ': different' if line.startswith(pkgpath + '/' + key + ': ') else line
                for line in original.splitlines()))
            reject(expected)
            build_version.write_text(original)
        with patch.object(sdk['elf'], 'read_elf_dynamic', return_value={'type': 3, 'soname': 'wrong.so.1'}):
            reject('common compression ELF SONAME differs')
        with patch.object(sdk['process'], 'capture', return_value=SimpleNamespace(stdout=b'1.2.2\n1.2.2\n1.5.7\n')):
            reject('common compression pkg-config version differs from the package')
print('PASS: compression upstream version, source, patches, loader ABI and pkg-config')
