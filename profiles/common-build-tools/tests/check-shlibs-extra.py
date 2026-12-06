#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check all three pkgsrc selectors for a private executable in the PLIST."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
for name in ('pkgsrc', 'bmake', 'patch', 'awk'):
    parser.add_argument('--' + name, type=Path, required=True)
args = parser.parse_args()
profile = Path(__file__).resolve().parents[1]
checker = Path('mk/check/check-shlibs.mk')
metadata = Path('mk/pkgformat/pkg/metadata.mk')

with tempfile.TemporaryDirectory(prefix='shlibs-extra.') as directory:
    work = Path(directory)
    for path in (checker, metadata):
        (work / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.pkgsrc / path, work / path)
    subprocess.run([args.patch, '-s', '-p1', '-i',
                    profile / 'patches/pkgsrc-shlibs-extra.patch'],
                   cwd=work, check=True)
    check_lines = (work / checker).read_text().splitlines()
    meta_lines = (work / metadata).read_text().splitlines()
    variables = [line for line in check_lines
                 if line.startswith(('_CHECK_SHLIBS_ERE=', '_CHECK_SHLIBS_EXTRA_AWK='))]
    first = next(i for i, line in enumerate(check_lines)
                 if 'CHECK_SHLIBS_ERE=${_CHECK_SHLIBS_ERE:Q}' in line)
    checker_command = ' '.join(line.strip().removesuffix('\\').rstrip()
                               for line in check_lines[first:first + 3]).removesuffix('|')
    native_command = next(line.strip().removesuffix('\\')
                          for line in meta_lines if line.lstrip().startswith('bins=`'))
    cross_command = next(line.strip().removesuffix('\\').rstrip().removesuffix('|')
                         for line in meta_lines if 'in extras || /(^|' in line
                         and line.lstrip().startswith('${AWK}'))
    (work / 'fixture.mk').write_text('\n'.join([
        *variables,
        'CHECK_SHLIBS_EXTRA?=',
        'AWK=' + str(args.awk),
        'PKGSRC_SETENV=env',
        'PREFIX=/usr/pkg',
        '_PLIST_NOKEYWORDS=PLIST',
        'checker:', '\t@cat PLIST | ' + checker_command,
        'native:', '\t@' + native_command + ' printf "%s\\n" $$bins',
        'cross:', '\t@' + cross_command,
    ]) + '\n')
    private = 'lib/runtime/runner'
    other = 'lib/runtime/util+test'
    standard = 'bin/launcher'
    library = 'lib/libexample.so'
    plist = [standard, private, private + '-backup', other,
             'lib/runtime/utiltest', 'lib/runtime/scratch', library]
    (work / 'PLIST').write_text('\n'.join(plist) + '\n')

    for target in ('checker', 'native', 'cross'):
        for extra in ('', private + ' ' + other + ' lib/runtime/missing'):
            result = subprocess.check_output([args.bmake, '-r', '-f', 'fixture.mk',
                                              'CHECK_SHLIBS_EXTRA=' + extra, target],
                                             cwd=work, text=True).splitlines()
            expected = [standard]
            if extra:
                expected += [private, other]
            if target == 'native':
                expected = ['/usr/pkg/' + path for path in expected]
            else:
                expected += [library]
            assert result == expected, (target, extra, result, expected)

print('PASS: private executables selected exactly once in the check and both metadata paths')
