#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""pkg_add meets REQUIRES of a versioned library by its SONAME and minor.

Usage: pkg-add-soname-requires.py PKGSRC_EXPORT CC NEW_WORK

The test compiles required_file_present of the exported
pkgtools/pkg_install/files/add/perform.c and checks it in NEW_WORK: a
required file is present when it exists, also below a Destdir; a library
lib*.so.MAJOR.MINOR is also present when its SONAME link names a file of the
same major with an equal or newer minor.
"""
from pathlib import Path
import subprocess
import sys

pkgsrc, cc, work = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
work.mkdir()
source = (pkgsrc / 'pkgtools/pkg_install/files/add/perform.c').read_text()
start = source.index('static int\ncompare_minor(')
end = source.index('/* check if all REQUIRES files')
harness = work / 'harness.c'
harness.write_text('''#include <limits.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
static char *xasprintf(const char *format, ...)
{
\tchar *out; va_list ap; va_start(ap, format);
\tif (vasprintf(&out, format, ap) < 0) abort();
\tva_end(ap); return out;
}
''' + source[start:end] + '''
int main(int argc, char **argv)
{
\treturn required_file_present(argv[1], argv[2]) ? 0 : 1;
}
''')
subprocess.run([cc, '-Wall', '-Werror', '-o', str(work / 'present'), str(harness)], check=True)

root = work / 'root'
(root / 'lib').mkdir(parents=True)
(root / 'lib/libz.so.1.4').write_bytes(b'lib')
(root / 'lib/libz.so.1.2').write_bytes(b'lib')
(root / 'lib/libz.so.1').symlink_to('libz.so.1.4')
(root / 'etc').mkdir()
(root / 'etc/file').write_bytes(b'x')


def present(name, prefix=str(root)):
    return subprocess.run([str(work / 'present'), prefix, name]).returncode == 0


cases = [('/lib/libz.so.1.3', True), ('/lib/libz.so.1.4', True), ('/lib/libz.so.1.3.9', True),
         ('/lib/libz.so.1.5', False), ('/lib/libz.so.2.0', False), ('/lib/libz.so.1.10', False),
         ('/etc/file', True), ('/etc/missing', False)]
for name, expected in cases:
    if present(name) != expected:
        sys.exit(f'FAIL: {name} present={not expected}, expected {expected}')
# The recorded file counts: the file name does not always give the SONAME.
(root / 'lib/libLLVM.so.23.1').write_bytes(b'lib')
(root / 'lib/libsql.so.3.54.1').write_bytes(b'lib')
(root / 'lib/libsql.so.0').symlink_to('libsql.so.3.54.1')
for name, expected in [('/lib/libLLVM.so.23.1', True), ('/lib/libsql.so.3.54.1', True),
                       ('/lib/libLLVM.so.23.0', False), ('/lib/libsql.so.3.54.0', False)]:
    if present(name) != expected:
        sys.exit(f'FAIL: {name} present={not expected}, expected {expected}')
# Without the SONAME link only the recorded file counts.
(root / 'lib/libz.so.1').unlink()
if present('/lib/libz.so.1.3') or not present('/lib/libz.so.1.2'):
    sys.exit('FAIL: without its SONAME link a library is met only by its recorded file')
print('PASS: REQUIRES is met by the recorded file, or a versioned library by its SONAME link and an equal or newer minor')
