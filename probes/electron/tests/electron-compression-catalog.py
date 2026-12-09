#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check one read of the shared export stage per change of selected recipe inputs."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import tempfile

owner = Path(__file__).resolve().parents[3] / 'pkgsrc/devel/electron44/files/build-electron.py'
spec = importlib.util.spec_from_file_location('electron', owner)
electron = importlib.util.module_from_spec(spec); spec.loader.exec_module(electron)
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp).resolve(); (root/'scripts').mkdir(); work=root/'work'; work.mkdir()
    (root/'state').write_text('one')
    names=('archivers/brotli','archivers/zstd','devel/zlib','archivers/minizip-ng','multimedia/ffmpeg9','textproc/libxml2','textproc/libxslt','graphics/libjpeg-turbo','graphics/libwebp','textproc/expat')
    stage=root/'stage-pkgsrc'; counter=root/'exports'; counter.write_text('')
    # The stage is read-only input: the stub records each read and rewrites it from the current state.
    (root/'scripts/pkgsrc-source-identity.py').write_text(f'''
from pathlib import Path
def git_package_identity(root, name, git):
    return {{'package':name, 'value':(root/'state').read_text()}}
def equivalent_effective_package(a,b):
    return a==b
def shared_export(stage, owner, git, sdk, patch):
    assert str(stage) == {str(stage)!r} and patch == '/selected/patch'
    Path({str(counter)!r}).write_text(Path({str(counter)!r}).read_text() + 'x')
    for name in {names!r}:
        recipe = Path(stage)/name; recipe.mkdir(parents=True, exist_ok=True)
        (recipe/'distinfo').write_text(name + (owner/'state').read_text())
    return stage
''')
    calls=lambda: counter.read_text()
    sdk={}
    native=SimpleNamespace(tool=lambda name:'/selected/'+name)
    o=SimpleNamespace(ports_source=root,work=work,git='/selected/git',ml_patch='/selected/patch',pkgsrc_export=stage,export_patch='/selected/patch',sdk_source='/selected/sdk',phase='configure')
    with patch.object(electron,'selected_control_git',return_value='/selected/git'):
        first=electron.compression_recipe_catalog(o,sdk,native,{})
        assert len(calls())==1 and set(first['recipes']) == {'archivers/brotli','archivers/zstd','textproc/expat'}
        (work/'configuration.json').write_text(json.dumps({'environment':{'EMBERBSD_COMPRESSION_RECIPE_CATALOG':json.dumps(first)}}))
        o.phase='build'
        assert electron.compression_recipe_catalog(o,sdk,native,{})==first and len(calls())==1
        # Reconfigure binds in scratch but must reuse the real work receipt.
        scratch=root/'scratch'; scratch.mkdir()
        o.phase='reconfigure'; o.native_binding_root=work; o.work=scratch
        assert electron.compression_recipe_catalog(o,sdk,native,{})==first and len(calls())==1
        o.shared_minizip=True; o.shared_ffmpeg=True; o.shared_xml=True; o.shared_image=True
        combined=electron.compression_recipe_catalog(o,sdk,native,{})
        assert len(calls())==2 and set(combined['recipes']) == {
            'archivers/brotli','archivers/zstd','devel/zlib','archivers/minizip-ng','multimedia/ffmpeg9',
            'textproc/libxml2','textproc/libxslt','graphics/libjpeg-turbo','graphics/libwebp','textproc/expat'}
        (work/'configuration.json').write_text(json.dumps({'environment':{'EMBERBSD_COMPRESSION_RECIPE_CATALOG':json.dumps(combined)}}))
        assert electron.compression_recipe_catalog(o,sdk,native,{}) == combined and len(calls())==2
        (root/'state').write_text('two')
        o.phase='build'
        try: electron.compression_recipe_catalog(o,sdk,native,{})
        except ValueError as error: assert 'reconfigure' in str(error)
        else: raise AssertionError('changed owner accepted by build')
        o.phase='reconfigure'
        changed=electron.compression_recipe_catalog(o,sdk,native,{})
        assert len(calls())==3 and changed['recipes']!=combined['recipes']
print('PASS: one stage read per effective owner change, unchanged build reuses catalog')
