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
import os
from pathlib import Path
import subprocess
import tempfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--bmake', type=Path, required=True)
p.add_argument('--work-parent', type=Path, required=True)
a = p.parse_args()
cross = Path(__file__).resolve().parents[1] / 'cross'
text = (cross / 'mk.conf').read_text()
start = text.find('# Every Clang cross build goes through ccache')
end = text.find('CLANGBASE=${TOOLDIR}\n', start)
if start < 0 or end < 0:
    raise SystemExit('mk.conf has no ccache block')
block = text[start:end]
for name in ('cross/mk.conf', 'cross/fortran.mk', '../common-graphics/mk.conf'):
    if 'PKGSRC_COMPILER:' not in (cross.parent / name).read_text() or \
            '[-1]} != "clang"' not in (cross.parent / name).read_text():
        raise SystemExit(name + ' compares the whole compiler chain, not its family')
# A caller's CCACHE_* variables must not reach the evaluation.
clean_env = {k: v for k, v in os.environ.items() if not k.startswith('CCACHE_')}
VARS = ('PKGSRC_COMPILER', 'CCACHE_BASE', 'CCACHE_DIR', 'PKG_FAIL_REASON', 'PKGSRC_MAKE_ENV')


def evaluate(work, query):
    f = work / 'fixture.mk'
    f.write_text(f'EMBERBSD_CROSS_HOST_PREFIX={work}/host\nTOOLDIR={work}/tools\n'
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
    if Path(first['CCACHE_DIR']) != w/'cache/ccache':
        raise SystemExit('unexpected cache directory ' + first['CCACHE_DIR'])

    def namespace(values):
        items = [i for i in values['PKGSRC_MAKE_ENV'].split() if i.startswith('CCACHE_NAMESPACE=')]
        if len(items) != 1 or not items[0].split('=', 1)[1].isdigit():
            raise SystemExit('missing or odd CCACHE_NAMESPACE in ' + values['PKGSRC_MAKE_ENV'])
        return items[0]
    for item in ('CCACHE_COMPILERTYPE=clang', 'CCACHE_MAXSIZE=20G', 'CCACHE_NOHASHDIR=true',
                 f'CCACHE_BASEDIR={w}/obj'):
        if item not in first['PKGSRC_MAKE_ENV'].split():
            raise SystemExit('missing ' + item + ' in ' + first['PKGSRC_MAKE_ENV'])
    # Another host LLVM package or another compiler binding is another namespace
    # in the same directory: a rebuilt toolchain never hits an old object.
    (w/'host/pkgdb/llvm-23.1.6').rename(w/'host/pkgdb/llvm-23.1.6nb1')
    second = evaluate(w, None)
    (w/'tools/commands/commands.json').write_text('{"cc": ["clang", "--sysroot=other"]}\n')
    third = evaluate(w, None)
    if len({namespace(first), namespace(second), namespace(third)}) != 3 or \
            {second['CCACHE_DIR'], third['CCACHE_DIR']} != {first['CCACHE_DIR']}:
        raise SystemExit('the cache namespace does not follow the compiler identity')
    # Every key query evaluates exactly what it did before ccache.
    query = evaluate(w, 'EMBERBSD_KEY_QUERY')
    if query['PKGSRC_COMPILER'] != 'clang' or query['CCACHE_DIR'] or query['PKGSRC_MAKE_ENV'] or query['PKG_FAIL_REASON']:
        raise SystemExit('the key query sees ccache: ' + repr(query))
print('PASS: Clang cross builds use ccache, namespaced by compiler identity; the key query does not see it')
