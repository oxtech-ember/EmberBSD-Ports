#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Verify that devel/ccache never builds or installs its documentation."""
import argparse
from pathlib import Path
import subprocess
import tempfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--upstream', type=Path, required=True, help='pristine pkgsrc tree')
p.add_argument('--bmake', type=Path, required=True)
p.add_argument('--work-parent', type=Path, required=True)
a = p.parse_args()
root = Path(__file__).resolve().parents[3]
patch = root/'profiles/common-build-tools/patches/ccache-no-docs.patch'
if not patch.is_file():
    raise SystemExit('missing ' + str(patch))
if 'ccache-no-docs.patch' not in (root/'pkgsrc/export.conf').read_text():
    raise SystemExit('ccache-no-docs.patch is not exported')


def show(work, source, variable):
    stripped = '\n'.join('' if line.lstrip().startswith('.include ') else line
                         for line in source.splitlines())
    f = work/'fixture.mk'
    f.write_text('OPSYS=NetBSD\n' + stripped +
                 '\nshow:\n\t@printf "%s\\n" "${' + variable + '}"\n')
    r = subprocess.run([str(a.bmake), '-r', '-m', '/', '-f', str(f), 'show'],
                       text=True, capture_output=True, check=True)
    return r.stdout


with tempfile.TemporaryDirectory(prefix='ccache-no-docs-', dir=a.work_parent) as work:
    w = Path(work)
    export = w/'devel/ccache'
    export.mkdir(parents=True)
    for name in ('Makefile', 'PLIST'):
        (export/name).write_bytes((a.upstream/'devel/ccache'/name).read_bytes())
    with patch.open('rb') as handle:
        subprocess.run(['/usr/bin/patch', '-s', '-p1', '-d', str(w)], stdin=handle, check=True)
    makefile = (export/'Makefile').read_text()
    plist = (export/'PLIST').read_text().splitlines()
    if '-DENABLE_DOCUMENTATION=OFF' not in show(w, makefile, 'CMAKE_CONFIGURE_ARGS').split():
        raise SystemExit('documentation is not disabled')
    for word in ('asciidoctor', 'ruby'):
        if word in makefile.lower():
            raise SystemExit('the recipe still mentions ' + word)
    if 'perl' in show(w, makefile, 'USE_TOOLS'):
        raise SystemExit('the recipe still needs Perl for documentation')
    if [line for line in plist if not line.startswith('@comment ')] != ['bin/ccache']:
        raise SystemExit('PLIST lists more than the program: ' + repr(plist))
print('PASS: ccache is built and installed without documentation, Ruby or Perl')
