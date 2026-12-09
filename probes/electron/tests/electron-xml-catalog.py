#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""XML/XSLT extend the existing single recipe-catalog export."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import tempfile
p=Path(__file__).resolve().parents[3]/'pkgsrc/devel/electron44/files/build-electron.py'
spec=importlib.util.spec_from_file_location('electron',p); e=importlib.util.module_from_spec(spec); spec.loader.exec_module(e)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp).resolve(); (root/'scripts').mkdir(); work=root/'work'; work.mkdir()
    names=('archivers/brotli','archivers/zstd','textproc/libxml2','textproc/libxslt','textproc/expat')
    stage=root/'stage-pkgsrc'; counter=root/'exports'; counter.write_text('')
    (root/'scripts/pkgsrc-source-identity.py').write_text(f'''
from pathlib import Path
def git_package_identity(root, name, git): return {{"package":name}}
def equivalent_effective_package(a,b): return a==b
def shared_export(stage, owner, git, sdk, patch):
    Path({str(counter)!r}).write_text(Path({str(counter)!r}).read_text() + 'x')
    for name in {names!r}:
        recipe = Path(stage)/name; recipe.mkdir(parents=True, exist_ok=True); (recipe/'distinfo').write_text(name)
    return stage
''')
    calls=lambda: counter.read_text()
    sdk={}; native=SimpleNamespace(tool=lambda name:'/selected/'+name)
    o=SimpleNamespace(ports_source=root,work=work,git='/selected/git',ml_patch='/selected/patch',pkgsrc_export=stage,export_patch='/selected/patch',sdk_source='/selected/sdk',phase='configure',shared_xml=True)
    with patch.object(e,'selected_control_git',return_value='/selected/git'):
        catalog=e.compression_recipe_catalog(o,sdk,native,{})
        assert set(catalog['recipes'])==set(names) and len(calls())==1
        (work/'configuration.json').write_text(json.dumps({'environment':{'EMBERBSD_COMPRESSION_RECIPE_CATALOG':json.dumps(catalog)}}))
        o.phase='build'; assert e.compression_recipe_catalog(o,sdk,native,{})==catalog and len(calls())==1
print('PASS: XML/XSLT read the shared export stage once and cached build selection')
