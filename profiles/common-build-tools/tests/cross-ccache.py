#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check the ccache block of the Clang cross profile.

Every Clang cross build uses ccache from the host prefix with one cache
directory whose namespace follows the host LLVM package and compiler binding.
A missing ccache fails the package.
The llvm reuse query and the build-input query see no ccache at all, so
receipts and digests keep their keys.
"""
import argparse
import hashlib
import json
import os
import re
import runpy
import sys
from pathlib import Path
import subprocess
import tempfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--bmake', type=Path, required=True)
p.add_argument('--work-parent', type=Path, required=True)
p.add_argument('--bindings', nargs=2, type=Path, metavar=('FIRST', 'SECOND'),
               help='also compile a real object through two prepared Clang tool directories')
p.add_argument('--sdk-source', type=Path, default=os.environ.get('EMBERBSD_SDK_SOURCE'))
a = p.parse_args()
if a.sdk_source:
    sys.path.insert(0, str(a.sdk_source / 'src'))
cross = Path(__file__).resolve().parents[1] / 'cross'
text = (cross / 'mk.conf').read_text()
start = text.find('# Every Clang cross build goes through ccache')
end = text.find('CLANGBASE=${TOOLDIR}\n', start)
if start < 0 or end < 0:
    raise SystemExit('mk.conf has no ccache block')
default_cache = next(line for line in (cross.parents[2] / 'pkgsrc/defaults.mk.conf').read_text().splitlines()
                     if line.startswith('EMBERBSD_CACHE_ROOT?='))
block = default_cache + '\n' + text[start:end]
for name in ('cross/mk.conf', 'cross/fortran.mk', '../common-graphics/mk.conf'):
    if 'PKGSRC_COMPILER:' not in (cross.parent / name).read_text() or \
            '[-1]} != "clang"' not in (cross.parent / name).read_text():
        raise SystemExit(name + ' compares the whole compiler chain, not its family')
# A caller's CCACHE_* variables must not reach the evaluation.
clean_env = {k: v for k, v in os.environ.items() if not k.startswith('CCACHE_') and k != 'EMBERBSD_CACHE_ROOT'}
VARS = ('PKGSRC_COMPILER', 'CCACHE_BASE', 'CCACHE_DIR', 'PKG_FAIL_REASON', 'PKGSRC_MAKE_ENV')


sys.path.insert(0, str(cross))
prepare = runpy.run_path(str(cross / 'prepare-tools.py'))
compiler_identity = prepare['compiler_identity']


def evaluate(work, query, digest='a', cache=None):
    binding = json.loads((work/'tools/commands/commands.json').read_bytes())
    compiler = dict(triplet='aarch64--netbsd', version='23.1.7', binaries={'cc': {'sha256': digest * 64}})
    key = compiler_identity(compiler, binding, {str(work / 'sysroot'): '@SYSROOT@'})
    settings = f'EMBERBSD_CACHE_ROOT={cache}\n' if cache else ''

    f = work / 'fixture.mk'
    f.write_text(settings + prepare["ccache_binding"]() + f'_EMBER_TARGET_COMPILER_ID={key}\n'
                 f'EMBERBSD_CROSS_HOST_PREFIX={work}/host\nTOOLDIR={work}/tools\n'
                 f'_EMBER_CROSS_TRIPLET=aarch64--netbsd\nWRKOBJDIR={work}/obj\n'
                 f'PKGSRC_COMPILER=clang\n' + (f'{query}=yes\n' if query else '') +
                 block + ''.join(f'show-{v}:\n\t@printf "%s\\n" "${{{v}}}"\n' for v in VARS))
    out = {}
    for v in VARS:
        r = subprocess.run([str(a.bmake), '-r', '-m', '/', '-f', str(f), 'show-' + v],
                           text=True, capture_output=True, check=True, env=clean_env)
        out[v] = r.stdout.strip()
    return out


with tempfile.TemporaryDirectory(prefix='cross-ccache-', dir=a.work_parent) as directory:
    w = Path(directory)
    (w/'host/bin').mkdir(parents=True)
    (w/'host/pkgdb/llvm-23.1.6').mkdir(parents=True)
    (w/'tools/commands').mkdir(parents=True)
    (w/'tools/commands/commands.json').write_text('{"cc": ["clang"]}\n')
    # No ccache in the host prefix: the package fails, the chain stays.
    missing = evaluate(w, None)
    if 'devel/ccache must be installed' not in ' '.join(missing['PKG_FAIL_REASON'].split()):
        raise SystemExit('a missing ccache does not fail the package: ' + repr(missing))
    (w/'host/bin/ccache').write_text('')
    first = evaluate(w, None)
    if first['PKG_FAIL_REASON']:
        raise SystemExit('ccache present but the package fails: ' + first['PKG_FAIL_REASON'])
    if first['PKGSRC_COMPILER'] != 'ccache clang':
        raise SystemExit('Clang cross builds do not use ccache: ' + first['PKGSRC_COMPILER'])
    if first['CCACHE_BASE'] == str(w/'host') or os.path.realpath(first['CCACHE_BASE']) != os.path.realpath(w/'host'):
        raise SystemExit('CCACHE_BASE must name the host prefix but differ from TOOLBASE as a string: ' + first['CCACHE_BASE'])
    # One cache directory and one limit for every target and compiler.
    if Path(first['CCACHE_DIR']) != w/'host/var/cache/ccache':
        raise SystemExit('unexpected cache directory ' + first['CCACHE_DIR'])

    def namespace(values):
        items = [i for i in values['PKGSRC_MAKE_ENV'].split() if i.startswith('CCACHE_NAMESPACE=')]
        if len(items) != 1 or not re.fullmatch('[0-9a-f]{64}', items[0].split('=', 1)[1]):
            raise SystemExit('missing or odd CCACHE_NAMESPACE in ' + values['PKGSRC_MAKE_ENV'])
        return items[0]
    for item in ('CCACHE_COMPILERTYPE=clang', 'CCACHE_MAXSIZE=20G', 'CCACHE_NOHASHDIR=true',
                 f'CCACHE_BASEDIR={w}/obj'):
        if item not in first['PKGSRC_MAKE_ENV'].split():
            raise SystemExit('missing ' + item + ' in ' + first['PKGSRC_MAKE_ENV'])
    # The same compiler and binding work across two project roots.
    moved = w / 'elsewhere'
    (moved/'tools/commands').mkdir(parents=True)
    (moved/'host/bin').mkdir(parents=True)
    (moved/'host/bin/ccache').touch()
    for root in (w, moved):
        args = ['clang', '--sysroot=' + str(root / 'sysroot')]
        (root/'tools/commands/commands.json').write_text(json.dumps(dict(cc=args)))
    left = evaluate(w, None)
    right = evaluate(moved, None, cache=w/'cache')
    if namespace(left) != namespace(right) or Path(right['CCACHE_DIR']) != w/'cache/ccache':
        raise SystemExit('a different workspace or cache path changed compiler identity')
    if ('CCACHE_COMPILERCHECK=string:' + namespace(left).split('=')[1]) not in left['PKGSRC_MAKE_ENV'].split():
        raise SystemExit('missing verified compiler check')
    if len({namespace(left), namespace(first), namespace(evaluate(w, None, digest='b'))}) != 3:
        raise SystemExit('the cache namespace does not follow compiler bytes and options')
    # Every key query evaluates exactly what it did before ccache.
    query = evaluate(w, 'EMBERBSD_KEY_QUERY')
    if query['PKGSRC_COMPILER'] != 'clang' or query['CCACHE_DIR'] or query['PKGSRC_MAKE_ENV'] or query['PKG_FAIL_REASON']:
        raise SystemExit('the key query sees ccache: ' + repr(query))
    if a.bindings:
        def compile_object(index, tools, *, cold=False):
            """Use the actual profile block and its generated compiler binding."""
            obj = w / f'project-{index}' / 'obj'
            cwd = obj / 'devel/probe/work/src'
            cwd.mkdir(parents=True, exist_ok=True)
            source = cwd / 'sample.c'
            source.write_text('#include <stdint.h>\nconst char *file = __FILE__;\nuint32_t sample(void){return 42;}\n')
            prepared = (tools / 'target.mk').read_text()
            triplet = re.search(r'^_EMBER_TARGET_TRIPLET:= (.+)$', prepared, re.M)[1]
            prefix = Path(re.search(r'^_EMBER_TARGET_NATIVE_PYTHON:= (.+)$', prepared, re.M)[1]).parents[1]
            makefile = obj / 'probe.mk'
            makefile.write_text(prepared + f'EMBERBSD_CROSS_HOST_PREFIX={prefix}\n'
                'EMBERBSD_CROSS_SYSROOT=${_EMBER_TARGET_SYSROOT}\n'
                f'WRKOBJDIR={obj}\nEMBERBSD_CACHE_ROOT={w}/real-cache\n' + block)
            raw = subprocess.check_output([str(a.bmake), '-r', '-m', '/', '-f', str(makefile),
                '-v', 'PKGSRC_MAKE_ENV', '-v', 'CCACHE_DIR', '-v', 'CPPFLAGS'], text=True, env=clean_env)
            settings, directory, flags = raw.splitlines()
            env = dict(clean_env, CCACHE_DIR=directory)
            env.update(item.split('=', 1) for item in settings.split() if item.startswith('CCACHE_'))
            cache = prefix / 'bin/ccache'
            compiler = tools / 'bin' / (triplet + '-clang')
            argv = [compiler, '-g', '-O2', *flags.split(), '-c', source, '-o', 'sample.o']
            # Keep the launcher in the cold run. BASEDIR makes __FILE__
            # relative to the compilation directory before Clang sees argv.
            if cold:
                env['CCACHE_DIR'] = str(w / 'empty-cache')
            subprocess.run([cache, *argv], cwd=cwd, env=env, check=True)
            data = (cwd / 'sample.o').read_bytes()
            for location in (obj, tools, Path(re.search(r'^_EMBER_TARGET_SYSROOT:= (.+)$', prepared, re.M)[1])):
                if os.fsencode(location) in data:
                    raise SystemExit('object contains a local build path')
            counters = json.loads(subprocess.check_output([cache, '--print-stats', '--format', 'json'], env=env))
            return hashlib.sha256(data).digest(), counters['direct_cache_hit'] + counters['preprocessed_cache_hit']

        baseline, hits = compile_object(1, a.bindings[0])
        moved, new_hits = compile_object(2, a.bindings[1])
        cold, cold_hits = compile_object(2, a.bindings[1], cold=True)
        if not (baseline == moved == cold and new_hits == hits + 1 and not cold_hits):
            raise SystemExit('relocated compilation changed the object or missed the shared cache')
        print('PASS: one real hit across two work trees and identical independent compiler output')
print('PASS: Clang cross builds use ccache, namespaced by compiler identity; the key query does not see it')
