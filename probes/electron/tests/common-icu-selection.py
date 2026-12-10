#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Verify selected host and target ICU source provenance."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
owner = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('build_electron', owner / '../../pkgsrc/devel/electron44/files/build-electron.py')
build = importlib.util.module_from_spec(spec); spec.loader.exec_module(build)
without_shared_icu = build.common_icu(SimpleNamespace(shared_icu=False), None, None, {}, None)
assert without_shared_icu == {}
assert 'v8_enable_temporal_systemicu' not in build.gn_arguments(without_shared_icu)
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp); ports = root/'ports'; export = root/'export'; sysroot = root/'sysroot'; stage = root/'stage'; work = root/'work'
    for recipe in (ports/'pkgsrc/textproc/icu', export/'textproc/icu'):
        (recipe/'patches').mkdir(parents=True); (recipe/'patches/patch-test').write_text('patch')
        (recipe/'distinfo').write_text('distinfo')
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    recipe = ports/'pkgsrc/textproc/icu'
    record = 'textproc/icu/distinfo: '+sha(recipe/'distinfo')+'\ntextproc/icu/patches/patch-test: '+sha(recipe/'patches/patch-test')+'\n'
    packages = (stage/'pkgdb/icu-host', sysroot/'usr/pkg/pkgdb/icu-target', sysroot/'usr/pkg/pkgdb/icu-devel-target')
    for pkg in packages:
        pkg.mkdir(parents=True); (pkg/'+BUILD_INFO').write_text(('PKGPATH=textproc/icu-devel\n' if pkg.name == 'icu-devel-target' else 'PKGPATH=textproc/icu\n')); (pkg/'+BUILD_VERSION').write_text(record)
    expected_libraries = {}
    def install_libraries(role, prefix, suffix, runtime, devel):
        (prefix / 'lib').mkdir()
        entries = {runtime: [], devel: []}
        for name in ('icuuc', 'icui18n'):
            stem = 'lib' + name
            filename = stem + '.79.dylib' if suffix == '.dylib' else stem + '.so.79'
            library = prefix / 'lib' / filename
            library.touch()
            link = library.with_name(stem + suffix)
            link.symlink_to(filename)
            entries[runtime].append(str(library.relative_to(prefix)))
            entries[devel].append(str(link.relative_to(prefix)))
            expected_libraries[f'emberbsd_{name}_{role}_library'] = str(library.resolve())
        for package, paths in entries.items():
            (package / '+CONTENTS').write_text('\n'.join(paths) + '\n')
    install_libraries('host', stage, '.dylib', packages[0], packages[0])
    install_libraries('target', sysroot / 'usr/pkg', '.so', packages[1], packages[2])
    work.mkdir(); (work/'selection.json').write_text(json.dumps({'identity': {'inputs': [str(packages[0]/'+BUILD_INFO')]}}))
    opts = SimpleNamespace(shared_icu=True, sysroot=sysroot, ports_source=ports, host_buildlink_pkgsrc=export)
    class Process:
        @staticmethod
        def capture(*args, **kwargs): return SimpleNamespace(stdout=b'79.1\n')
    env = {'EMBERBSD_ELECTRON_HOST_BUILDLINK_WORK': str(work)}
    native = SimpleNamespace(host={'os': 'Darwin'}, tool=lambda _: '/pkg-config')
    gn_values = build.common_icu(opts, {'process': Process()}, native, env, root/'view')
    for name, path in expected_libraries.items():
        assert gn_values[name] == path
    assert env['EMBERBSD_SHARED_ICU_VERSION'] == '79.1'
    assert env['EMBERBSD_SHARED_ICU_SOURCE_SHA256']
    assert gn_values['v8_enable_temporal_systemicu'] is True
    assert 'v8_enable_temporal_systemicu = true\n' in build.gn_arguments(gn_values)
    (packages[1]/'+BUILD_VERSION').write_text(record.replace(sha(recipe/'distinfo'), '0'*64))
    try:
        build.common_icu(opts, {'process': Process()}, native, env, root/'view')
    except ValueError: pass
    else: raise AssertionError('stale target source metadata accepted')
    (packages[0]/'+BUILD_INFO').unlink()
    try:
        build.common_icu(opts, {'process': Process()}, native, env, root/'view')
    except (ValueError, FileNotFoundError): pass
    else: raise AssertionError('missing host package accepted')
print('PASS: common ICU source identity and missing/mismatch checks')
