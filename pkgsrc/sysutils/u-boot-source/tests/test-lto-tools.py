# SPDX-License-Identifier: BSD-2-Clause
# Developed with AI assistance.
"""Check that the Clang LTO tool names cost a fixed number of compiler starts."""
import sys
sys.dont_write_bytecode = True
import subprocess
import tempfile
from pathlib import Path
from common import arguments

opts = arguments('Count compiler starts in the U-Boot LTO tool selection', compiler=False)
gmake = (opts.host_prefix / 'bin/gmake').resolve(strict=True)
if not gmake.is_relative_to(opts.host_prefix):
    raise SystemExit('gmake resolves outside the selected host prefix')
lines = (opts.source / 'Makefile').read_text().splitlines()
start = lines.index('ifeq ($(LTO_ENABLE),y)')
block = '\n'.join(lines[start:lines.index('endif', start) + 1])
assert '-print-prog-name=llvm-ar' in block and '-print-prog-name=llvm-nm' in block


def compiler_starts(shell_calls):
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        count = work / 'count'
        count.write_text('')
        compiler = work / 'cc'
        compiler.write_text('#!/bin/sh\necho x >> "%s"\necho "${1##*=}"\n' % count)
        compiler.chmod(0o755)
        (work / 'Makefile').write_text(
            'export AR NM\nLTO_ENABLE := y\ncc-name := clang\n' + block +
            '\n' + 'X := $(shell :)\n' * shell_calls +
            'all:\n\t@echo $(AR) $(NM)\n')
        output = subprocess.run([gmake, '-s', '-C', work, 'CC=%s' % compiler],
                                check=True, text=True, capture_output=True,
                                timeout=120).stdout
        assert output.split() == ['llvm-ar', 'llvm-nm'], output
        return len(count.read_text().split())


few, many = compiler_starts(1), compiler_starts(8)
if few != many:
    raise SystemExit('compiler starts grow with shell commands: %d -> %d' % (few, many))
print('LTO tool names need', few, 'compiler starts')
