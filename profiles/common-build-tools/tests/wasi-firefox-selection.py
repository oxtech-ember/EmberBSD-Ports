#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Check the exported Firefox WASI build graph without running package builds."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile


def query(bmake, pkgsrc, recipe, makeconf, work, arch, variables):
    env = dict(os.environ, MAKECONF=str(makeconf), PKGSRCDIR=str(pkgsrc),
               EMBERBSD_PKGSRCDIR=str(pkgsrc))
    command = [str(bmake), '-C', str(pkgsrc / recipe),
               'WRKOBJDIR=' + str(work / arch / 'objects')]
    fields = ('MACHINE_ARCH', *variables)
    for variable in fields:
        command.extend(('-V', '${' + variable + '}'))
    result = subprocess.run(command, env=env, capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(f'{recipe}: bmake failed:\n{result.stderr}')
    lines = result.stdout.splitlines()
    require(len(lines) == len(fields), f'{recipe}: incomplete bmake output')
    values = dict(zip(fields, (line.strip() for line in lines)))
    require(values['MACHINE_ARCH'] == arch, f'{recipe}: unexpected target architecture')
    return values


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pkgsrc', type=Path, required=True)
    parser.add_argument('--bmake', type=Path, required=True)
    parser.add_argument('--amd64-makeconf', type=Path, required=True)
    parser.add_argument('--aarch64-makeconf', type=Path, required=True)
    parser.add_argument('--work-parent', type=Path, required=True)
    args = parser.parse_args()
    for path in (args.pkgsrc, args.bmake, args.amd64_makeconf,
                 args.aarch64_makeconf, args.work_parent):
        if not path.is_absolute() or not path.exists():
            parser.error('select existing absolute pkgsrc, bmake, makeconf, and work paths')
    require((args.pkgsrc / 'lang/wasi-libcxx/Makefile').is_file(),
            'export lacks the replacement wasi-libcxx recipe')
    for mode in ('noeh', 'eh'):
        require((args.pkgsrc / f'lang/wasi-libcxx/tests/{mode}.cpp').is_file(),
                f'export lacks the {mode} WASI C++ consumer fixture')

    variables = ('TOOL_DEPENDS', 'BUILD_DEPENDS', 'DEPENDS', 'CONFIGURE_ARGS',
                 'CONFIGURE_ENV', 'PKG_FAIL_REASON', 'TOOLBASE', 'CHECK_PORTABILITY',
                 'TOOL_PYTHONBIN', 'NATIVE_MACHINE_GNU_PLATFORM')
    with tempfile.TemporaryDirectory(prefix='wasi-firefox-selection-',
                                     dir=args.work_parent) as temporary:
        work = Path(temporary)
        for conf, arch in ((args.amd64_makeconf, 'x86_64'),
                           (args.aarch64_makeconf, 'aarch64')):
            values = query(args.bmake, args.pkgsrc, 'www/firefox',
                           conf, work, arch, variables)
            require(not values['PKG_FAIL_REASON'], 'Firefox selection failed: ' +
                    values['PKG_FAIL_REASON'])
            tools = values['TOOLBASE']
            require(Path(tools).is_absolute(), 'Select an absolute tool prefix')
            dependencies = values['TOOL_DEPENDS']
            for package in ('wasi-libc', 'wasi-libcxx', 'wasi-compiler-rt', 'lld'):
                require(any(dep.endswith('/' + package) for dep in dependencies.split()),
                        'Firefox lacks the native tool ' + package)
                require(not any(dep.endswith('/' + package)
                                for field in ('BUILD_DEPENDS', 'DEPENDS')
                                for dep in values[field].split()),
                        'Firefox requested a target copy of ' + package)
            require(f'--with-wasi-sysroot={tools}/wasi' in values['CONFIGURE_ARGS'].split(),
                    'Firefox did not select its WASI sysroot')
            require('--without-wasm-sandboxed-libraries' not in values['CONFIGURE_ARGS'],
                    'Firefox disabled sandboxed WASM libraries')
            require(f'WASM_CC={tools}/bin/clang' in values['CONFIGURE_ENV'].split() and
                    f'WASM_CXX={tools}/bin/clang++' in values['CONFIGURE_ENV'].split(),
                    'Firefox lacks native WASI compiler selections')

            require(values['CHECK_PORTABILITY'] == 'no',
                    f'{arch}: cross builds must skip the full source scan by default')
            host = values['NATIVE_MACHINE_GNU_PLATFORM']
            python = values['TOOL_PYTHONBIN']
            require(host and f'--host={host}' in values['CONFIGURE_ARGS'].split(),
                    f'{arch}: Firefox did not select the native host')
            require(python and f'PYTHON3={python}' in values['CONFIGURE_ENV'].split(),
                    f'{arch}: Firefox did not select the native Python')

        rejected = query(args.bmake, args.pkgsrc, 'lang/libclc',
                         args.amd64_makeconf, work, 'x86_64', ('PKG_FAIL_REASON',))
        require('not prepared in the common profile' in rejected['PKG_FAIL_REASON'],
                'LLVM family guard accepted an unprepared consumer')

    print('Firefox WASI and LLVM selection checks passed')


if __name__ == '__main__':
    main()
