#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check Heimdal test selectors while preserving installed programs and generators."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--source', type=Path, required=True, help='upstream-patched Heimdal source')
p.add_argument('--bmake', type=Path, required=True)
p.add_argument('--gmake', type=Path, required=True)
p.add_argument('--patch', type=Path, required=True)
p.add_argument('--work-parent', type=Path, required=True)
a = p.parse_args()
root = Path(__file__).resolve().parents[3]
recipe = root/'pkgsrc/security/heimdal'
patch = recipe/'patches/patch-zz-optional-test-programs'
plist_entry = chr(36)+'{PLIST.tests}lib/windc.la'
if plist_entry not in (recipe/'PLIST').read_text().splitlines():
    raise SystemExit('test plugin PLIST entry is not conditional')
expected = re.search(r'^SHA1 \(patch-zz-optional-test-programs\) = ([a-f0-9]+)$',
                     (recipe/'distinfo').read_text(), re.M)
if not expected or hashlib.sha1(patch.read_bytes()).hexdigest() != expected.group(1):
    raise SystemExit('Heimdal patch digest differs')
dirs = ('lib/roken', 'lib/krb5', 'lib/gssapi', 'lib/hcrypto', 'lib/hdb',
        'lib/kadm5', 'lib/otp', 'kdc', 'kadmin')
paths = [sub + '/Makefile.am' for sub in dirs]
paths += ['configure.ac', 'Makefile.am', 'appl/Makefile.am']
with tempfile.TemporaryDirectory(prefix='heimdal-options-', dir=a.work_parent) as work:
    w = Path(work)
    for name in paths:
        target = w/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((a.source/name).read_bytes())
    with patch.open('rb') as inp:
        subprocess.run([str(a.patch), '-s', '-p0', '-d', str(w)], stdin=inp, check=True)
    source = (recipe/'options.mk').read_text()
    source = '\n'.join('' if line.lstrip().startswith('.include ') else line
                       for line in source.splitlines())
    for selection, enabled in (('', False), ('tests', True)):
        f = w/'options.mk'
        f.write_text('PKG_OPTIONS='+selection+'\n'+source+
                     '\nshow:\n\t@printf "%s\\n" "${MAKE_FLAGS} ${CONFIGURE_ARGS}" "${TEST_TARGET}" "${PLIST.tests}"\n')
        r = subprocess.run([str(a.bmake), '-r', '-m', '/', '-f', str(f), 'show'],
                           text=True, capture_output=True)
        if r.returncode:
            raise SystemExit(r.stderr)
        flags, target, plist = r.stdout.splitlines()
        names = ('--disable-test-programs', 'HEIMDAL_LIBRARIES_FOR_TESTS=',
                 'HEIMDAL_TESTS_DIR=', 'HEIMDAL_APPL_TEST_DIR=', 'HEIMDAL_GSSMASK_DIR=')
        if any((name in flags.split()) == enabled for name in names) or (target == 'check') != enabled or (plist == 'yes') != enabled:
            raise SystemExit('incorrect Heimdal package selection')
        for sub in dirs:
            program_source = (w/sub/'Makefile.am').read_text()
            options = re.search(r'(?m)^if BUILD_TEST_PROGRAMS\n(noinst_PROGRAMS = .*)\n'
                                r'else\n(noinst_PROGRAMS =)\nendif$', program_source)
            if not options:
                raise SystemExit('test program control missing in ' + sub)
            assignments = [options.group(1 if enabled else 2)]
            if sub == 'lib/roken':
                if 'noinst_PROGRAMS += make-roken' not in program_source:
                    raise SystemExit('native generator missing')
                assignments.append('noinst_PROGRAMS += make-roken')
            f.write_text('\n'.join(assignments) + '\nshow:\n\t@echo $(noinst_PROGRAMS)\n')
            cmd = [str(a.gmake), '-s', '-f', str(f), 'show']
            value = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.split()
            if enabled and not value:
                raise SystemExit('tests-on programs missing in '+sub)
            if not enabled and value != (['make-roken'] if sub == 'lib/roken' else []):
                raise SystemExit('tests-off program selection changed in '+sub)
    for rel, excluded in (("Makefile.am", {"tests"}), ("appl/Makefile.am", {"test", "gssmask"})):
        lines = (w/rel).read_text().splitlines()
        start = next(i for i, line in enumerate(lines) if line.startswith(("SUBDIRS =", "SUBDIRS+=")))
        end = start + 1
        while lines[end-1].rstrip().endswith(chr(92)):
            end += 1
        variables = [line for line in lines if line.startswith(
            ("HEIMDAL_TESTS_DIR =", "HEIMDAL_APPL_TEST_DIR =", "HEIMDAL_GSSMASK_DIR ="))]
        f = w/"subdirs.mk"
        f.write_text("kcm_dir = kcm\nam__append_1 = doc\ndir_afsutil = afsutil\ndir_otp = otp\ndir_dce = dceutils\n" +
                     "\n".join(variables + lines[start:end]) + "\nshow:\n\t@echo $(SUBDIRS)\n")
        base = [str(a.gmake), "-s", "-f", str(f), "show"]
        on = subprocess.run(base, capture_output=True, text=True, check=True).stdout.split()
        off = subprocess.run(base + ["HEIMDAL_TESTS_DIR=", "HEIMDAL_APPL_TEST_DIR=", "HEIMDAL_GSSMASK_DIR="],
                             capture_output=True, text=True, check=True).stdout.split()
        if set(on) - set(off) != excluded or set(off) - set(on):
            raise SystemExit("incorrect test-only subdirectory control in " + rel)
    for rel in ('include/Makefile.am', 'lib/com_err/Makefile.am', 'lib/asn1/Makefile.am'):
        if rel in paths:
            raise SystemExit('a required native generator was touched')
print('PASS: Heimdal opt-in test programs and preserved generator selection')
