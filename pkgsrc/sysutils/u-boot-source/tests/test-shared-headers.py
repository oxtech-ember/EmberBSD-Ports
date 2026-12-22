# SPDX-License-Identifier: BSD-2-Clause
# Developed with AI assistance.
"""Check that U-Boot can use the shared zlib sources and libfdt header."""
import sys
sys.dont_write_bytecode = True
import subprocess
import tempfile
from pathlib import Path
from common import arguments

args = arguments('Compile shared zlib for a NetBSD triple and check libfdt.h includes')
zlib = args.source / 'lib/zlib'
libfdt = args.source / 'scripts/dtc/libfdt'
clang = [args.clang, '--target=riscv32--netbsd', '-march=rv32imac', '-mabi=ilp32',
         '-nostdinc', '-ffreestanding', '-fsyntax-only', '-Wno-everything',
         '-Werror=implicit-function-declaration']
flags = [word for line in (zlib / 'Makefile').read_text().splitlines()
         if line.startswith('ccflags-y +=') for word in line.split()[2:]]
assert '-DZ_SOLO' in flags, flags

with tempfile.TemporaryDirectory(prefix='uboot-shared-headers-') as directory:
    work = Path(directory)
    # Provide only the declarations that the checked sources take from U-Boot.
    (work / 'linux').mkdir()
    (work / 'stddef.h').write_text('typedef __SIZE_TYPE__ size_t;\n#define NULL ((void *)0)\n')
    for name in ('linux/string.h', 'string.h', 'linux/types.h'):
        (work / name).write_text(
            '#include <stddef.h>\nvoid *memcpy(void *, const void *, size_t);\n'
            'void *memset(void *, int, size_t);\n')

    def check(name, *command):
        result = subprocess.run([str(x) for x in (*clang, f'-I{work}', *command)],
                                text=True, capture_output=True)
        if result.returncode:
            sys.stderr.write(result.stderr)
            raise SystemExit(name + ' does not compile inside U-Boot')

    for name in ('inflate.c', 'inffast.c', 'inftrees.c'):
        check(name, *flags, zlib / name)
    adapter = work / 'adapter.c'
    adapter.write_text('#include "%s"\n#ifndef __NetBSD__\n#error lost target macro\n#endif\n'
                       'z_stream stream;\n' % (args.source / 'include/u-boot/zlib.h'))
    check('include/u-boot/zlib.h', adapter)
    # A consumer includes libfdt.h by path, without the libfdt directory in -I.
    header = (libfdt / 'libfdt.h').read_text()
    for name in ('libfdt_env.h', 'fdt.h'):
        if '#include "%s"' % name not in header:
            raise SystemExit('libfdt.h does not include its own ' + name)
print('shared zlib compiles and libfdt.h uses its own directory')
