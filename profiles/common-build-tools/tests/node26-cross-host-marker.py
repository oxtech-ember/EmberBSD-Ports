#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check default cross host selection is keyed and guarded before configure."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

parser = argparse.ArgumentParser()
for name in ('bmake', 'makeconf', 'pkgsrc', 'make-module-dir'):
    parser.add_argument('--' + name, type=Path, required=True)
parser.add_argument('--temp-root', type=Path, default=Path(tempfile.gettempdir()))
a = parser.parse_args()
paths = {name: getattr(a, name).resolve(strict=True) for name in
         ('bmake', 'makeconf', 'pkgsrc', 'make_module_dir', 'temp_root')}
env = dict(os.environ, MAKECONF=str(paths['makeconf']))
cmd = [str(paths['bmake']), '-m', str(paths['make_module_dir']),
       '-C', str(paths['pkgsrc'] / 'lang/nodejs')]
variables = ['NODE_HOST_PROVIDER_PREFIX', 'NODE_HOST_ICU_PREFIX',
             'WRKDIR_BASENAME', '_NODE_HOST_SELECTION_MARKER', '_NODE_HOST_SELECTION_SHA',
             'NODE_COMMON_INCLUDES', 'CPPFLAGS', '_BUILD_DEFS']
for var in variables:
    cmd += ['-V', '${' + var + '}']
p = subprocess.run(cmd, env=env, text=True, capture_output=True, check=True)
values = p.stdout.splitlines()
assert len(values) == len(variables), values
provider, icu, work, marker, digest, includes, flags, build_defs = values
assert provider and icu == provider, values
private = {'NODE_HOST_PROVIDER_PREFIX', 'NODE_HOST_ICU_PREFIX', 'NODE_HOST_RUNTIME_VIEW'}
assert private.isdisjoint(build_defs.split()), build_defs
assert re.fullmatch(r'[0-9a-f]{64}', digest), values
assert re.search(r'-[0-9A-Fa-f]+$', work), values
assert marker.endswith('/' + work + '/.node-host-selection'), values

assert includes == str(Path(marker).parent / 'ember-common-includes'), values
assert '-I' + includes in flags.split(), flags

# Run the real pkgsrc tool override and phase-cache target in an isolated
# object tree. This catches a stale, unkeyed .tools_makevars.mk path.
with tempfile.TemporaryDirectory(prefix='node26-override-tools-',
                                 dir=paths['temp_root']) as scratch:
    obj = Path(scratch) / 'obj'
    obj.mkdir()
    stage = [str(paths['bmake']), '-m', str(paths['make_module_dir']),
             '-C', str(paths['pkgsrc'] / 'lang/nodejs'),
             f'WRKOBJDIR={obj}', 'override-tools', 'tools-vars']
    p = subprocess.run(stage, env=env, text=True, capture_output=True)
    if p.returncode:
        raise SystemExit(p.stdout + p.stderr)
    workdir = obj / 'lang/nodejs' / work
    assert (workdir / '.tools_makevars.mk').is_file(), workdir
    unkeyed = re.sub(r'-[0-9A-Fa-f]+$', '', work)
    assert not (obj / 'lang/nodejs' / unkeyed / '.tools_makevars.mk').exists()
print('Node cross default host prefixes, keyed work and full marker: PASS')
