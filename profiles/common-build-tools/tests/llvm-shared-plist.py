#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Shared LLVM install must materialize the selected PLIST.
import os
from pathlib import Path
import subprocess
import sys
import tempfile

BMAKE = os.environ.get('BMAKE') or sys.exit('BMAKE must name selected BSD make')
TMPDIR = os.environ.get('TMPDIR') or sys.exit('TMPDIR must name a C-local scratch directory')
root = Path(__file__).resolve().parents[1]
makefile = root / '../../pkgsrc/lang/llvm/Makefile'
text = makefile.read_text()
framework = text.index('.include "../../mk/bsd.pkg.mk"')
guard = '.if defined(_EMBERBSD_LLVM_SHARED_DEVEL)\n'


def shared_block(start):
    begin = text.index(guard, start)
    return text[begin:text.index('\n.endif', begin)] + '\n.endif\n'


# Exercise the package hooks before the framework and their recipe after it.
hooks = shared_block(0)
install = shared_block(framework)
assert 'do-install: llvm-shared-install' in hooks
assert text.count('llvm-shared-install: ${PLIST}') == 1
assert 'llvm-shared-install: ${PLIST}' in install

with tempfile.TemporaryDirectory(prefix='llvm-shared-plist-', dir=TMPDIR) as directory:
    work = Path(directory)
    (work / 'source').mkdir()
    (work / 'files').mkdir()
    (work / 'stage').mkdir()
    for name, entry in (
        ('full', 'full-entry'),
        ('runtime', 'runtime-entry'),
        ('devel', 'devel-entry'),
        ('selected', 'devel-entry'),
    ):
        (work / name).write_text(entry + '\n')
    selector = work / 'files/select-package-stage.py'
    selector.write_text('''from pathlib import Path
import sys
selected = Path(sys.argv[-1])
if not selected.is_file():
    raise SystemExit(f"missing selected PLIST: {selected}")
if selected.read_text() != "devel-entry\\n":
    raise SystemExit("selected PLIST does not match the devel partition")
''')
    recipe = work / 'Makefile'
    recipe_text = f'''_EMBERBSD_LLVM_SHARED_DEVEL= yes
WRKDIR= {work}
EMBERBSD_LLVM_SHARED_STAGE= {work}/stage
DESTDIR= {work}/dest
PREFIX= /usr/pkg
TOOL_PYTHONBIN= {sys.executable}
FILESDIR= {work}/files
EMBERBSD_SDK_SOURCE= {work}
LLVM_FULL_PLIST_SRC= {work}/full
LLVM_RUNTIME_PLIST_SRC= {work}/runtime
LLVM_DEVEL_PLIST_SRC= {work}/devel
{hooks}

# Model pkgsrc's later PLIST definition from mk/plist/plist.mk.
PLIST= {work}/.PLIST
PLIST_SRC= {work}/selected
${{PLIST}}: ${{PLIST_SRC}}
\t${{TOOL_PYTHONBIN}} -c "import shutil; shutil.copyfile('${{.ALLSRC}}', '${{.TARGET}}')"

'''
    recipe.write_text(recipe_text + install)
    result = subprocess.run(
        [BMAKE, '-C', str(work), '-f', str(recipe), 'do-install'],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if result.returncode:
        raise SystemExit(result.stdout)
    selected = work / '.PLIST'
    assert selected.is_file() and selected.read_text() == 'devel-entry\n'
print('PASS: shared install generates the selected PLIST after alternate lists')
