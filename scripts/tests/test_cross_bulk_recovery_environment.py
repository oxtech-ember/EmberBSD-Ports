#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Verify the actual batched recovery query preserves values and errors."""
from pathlib import Path
import os
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[1] / 'cross-bulk.sh').read_text()
start = source.index('    recovery_vars=$(mk ')
end = source.index('    pkg_add_wrapper "$real_pkg_add"', start)
with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    script = root / 'check.sh'
    script.write_text('''#!/bin/sh
PKGSRCDIR=/fixture/ports
mk() {
    printf '%s\\n' "$@" >> "$CALLS"
    [ "$QUERY_STATUS" = 0 ] || return "$QUERY_STATUS"
    printf '%s\\n' "$QUERY_VALUES"
}
load() {
''' + source[start:end] + '''
}
load || exit $?
printf '<%s>\\n' "$real_pkg_add" "$target_pkg_info" "$target_settings" "$packages"
''')
    calls = root / 'calls'
    def run(values, status=0):
        calls.write_text('')
        result = subprocess.run(['sh', str(script)], capture_output=True, text=True,
                                env=dict(os.environ, CALLS=str(calls),
                                         QUERY_STATUS=str(status), QUERY_VALUES=values))
        assert calls.read_text().splitlines() == [
            '-C', '/fixture/ports/pkgtools/pkg_install', 'show-vars',
            'VARNAMES=NATIVE_PKG_ADD_CMD PKG_INFO CROSSTARGETSETTINGS PACKAGES']
        return result
    fields = ['/native/sbin/pkg_add -K /native/db', '/native/sbin/pkg_info -K /target/db',
              'TARGET_ARCH=aarch64 TARGET_SETTING=selected', '/build/packages with spaces']
    result = run('\n'.join(fields))
    assert result.returncode == 0 and not result.stderr, result.stderr
    assert result.stdout == ''.join('<' + item + '>\n' for item in fields)
    fields[2] = ''
    result = run('\n'.join(fields))
    assert result.returncode == 0 and result.stdout == ''.join('<' + item + '>\n' for item in fields)
    for index, message in [(0, 'NATIVE_PKG_ADD_CMD is empty'), (1, 'The target PKG_INFO is empty')]:
        invalid = fields.copy(); invalid[index] = ''
        result = run('\n'.join(invalid))
        assert result.returncode == 2 and message in result.stderr and not result.stdout
    # Last mandatory field is empty/truncated: the record is rejected before use.
    for values in ('\n'.join(fields[:-1]), '\n'.join(fields[:-1]) + '\n',
                   '\n'.join(fields) + '\nextra', ''):
        result = run(values)
        assert result.returncode == 2 and not result.stdout
        assert 'Unexpected package recovery environment metadata' in result.stderr
    result = run('\n'.join(fields), status=1)
    assert result.returncode == 2 and not result.stdout
print('PASS: one recovery query, intact fields, optional empty settings, malformed/missing values and query failure')

with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    body = source[source.index("target_fields='NATIVE_PKG_ADD_CMD"):source.index('\nbuild()\n')]
    script = root / 'build-environment.sh'
    script.write_text("""set -eu
run=$1
PKGSRCDIR=/selected
wrkobj=
mk() {
    printf '%s\\n' "$*" >> "$run/calls"
    [ "$QUERY_STATUS" = 0 ] || return "$QUERY_STATUS"
    cat "$run/target"
}
""" + body + """
build_environment || exit 1
printf '<%s>\\n' "$real_pkg_add" "$target_pkg_info" "$target_settings" "$target_database" \\
    "$wrkobj" "$packages" "$native_database" "$native_pkg_info"
""")
    fields = ['/tools/pkg_add', '/tools/pkg_info -K /target/db', '', '/target/db',
              '', '/packages with spaces', '/native/db', '/tools/pkg_info -K /native/db']
    query = '-C /selected/pkgtools/pkg_install show-vars VARNAMES=NATIVE_PKG_ADD_CMD PKG_INFO CROSSTARGETSETTINGS _PKG_DBDIR WRKOBJDIR PACKAGES _HOST_PKG_DBDIR HOST_PKG_INFO'
    def run_build(rows, status=0):
        (root / 'target').write_text(rows)
        (root / 'calls').write_text('')
        env = dict(os.environ, QUERY_STATUS=str(status))
        result = subprocess.run(['sh', str(script), str(root)], capture_output=True,
                                text=True, env=env)
        return result, (root / 'calls').read_text().splitlines()
    result, calls = run_build('\n'.join(fields) + '\n')
    assert result.returncode == 0, result.stderr
    assert result.stdout == ''.join('<' + item + '>\n' for item in fields)
    assert calls == [query]
    optional_fields = fields.copy()
    optional_fields[3] = optional_fields[6] = ''
    result, calls = run_build('\n'.join(optional_fields) + '\n')
    assert result.returncode == 0, result.stderr
    assert result.stdout == ''.join('<' + item + '>\n' for item in optional_fields)
    assert calls == [query]
    for index in (0, 1, 5, 7):
        invalid = fields.copy()
        invalid[index] = ''
        result, calls = run_build('\n'.join(invalid) + '\n')
        assert result.returncode != 0, (index, result.stdout, result.stderr)
        assert calls == [query]
    for rows in ('\n'.join(fields[:-1]) + '\n',
                 '\n'.join(fields) + '\nextra\n', ''):
        result, calls = run_build(rows)
        assert result.returncode != 0, (rows, result.stdout, result.stderr)
        assert calls == [query]
    result, calls = run_build('\n'.join(fields) + '\n', status=1)
    assert result.returncode != 0 and calls == [query]
print('PASS: one combined build query preserves empty settings and rejects missing, extra, or failed records')
