#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Recipes take build-host programs from native
# TOOL_DEPENDS packages, not from EMBERBSD_*HOST* path settings. The names
# below are the settings that remain; the list may only shrink. Convert a
# user to a native package and delete its name here; never add a name.
# Usage: recipe-host-variables.sh [PKGSRC_OVERLAY]
set -eu
[ "$#" -le 1 ] || { echo 'Usage: recipe-host-variables.sh [PKGSRC_OVERLAY]' >&2; exit 2; }
root=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
tree=${1:-$root/pkgsrc}
[ -d "$tree" ] || { echo "No recipe tree: $tree" >&2; exit 2; }
allowed='EMBERBSD_CROSS_HOST_PREFIX
EMBERBSD_HOST_COMPILER_FAMILY
EMBERBSD_HOST_PREFIX
EMBERBSD_HOST_PYTHON
EMBERBSD_LLVM_LIBC_HOST_PREFIX
EMBERBSD_PERL_HOST_GENERATE
EMBERBSD_PERL_HOST_MINIPERL
EMBERBSD_PERL_HOST_PYTHON
EMBERBSD_PERL_TARGET_HOST
EMBERBSD_UNDICI_HOST_PREFIX
EMBERBSD_WASI_HOST_PREFIX'
# Lower this number with every removed name; it guards against additions.
max=11
[ "$(printf '%s\n' "$allowed" | wc -l | tr -d ' ')" -le "$max" ] ||
    { echo 'FAIL: the allowed EMBERBSD_*HOST* list grew' >&2; exit 1; }
# Match public settings. Private make symbols and yes/no comparisons do
# not select executables. Python producers also write tool names to a
# child environment after SDK validation. Check their ambient inputs.
host_settings()
{
    awk '
        /[.]md:/ { next }
        /[.]py:/ && !/(^|[^[:alnum:]_])(environ|getenv)([^[:alnum:]_]|$)/ { next }
        {
            sub(/^[^:]*:/, "")
            if ($0 ~ /^[[:space:]]*(#|[.]error[[:space:]])/) next
            if ($0 ~ /^[.][[:space:]]*(if|elif)[[:space:]]/) {
                gsub(/[$][{]EMBERBSD_[A-Z0-9_]*HOST[A-Z0-9_]*:U(no|yes)[}][[:space:]]*(!=|==)[[:space:]]*"(yes|no)"/, "")
            }
            while (match($0, /(^|[^[:alnum:]_])EMBERBSD_[A-Z0-9_]*HOST[A-Z0-9_]*/)) {
                name = substr($0, RSTART, RLENGTH)
                sub(/^[^E]/, "", name)
                print name
                $0 = substr($0, RSTART + RLENGTH)
            }
        }
    ' | sort -u
}

# Exercise each input channel before scanning the tree. A boolean switch is
# harmless only in the condition, not when the same name supplies a command.
sample=$(host_settings <<'FIXTURE'
pkg/Makefile:_EMBERBSD_RUST_HOST_ARGS= --macos-sdk
pkg/Makefile:.if ${EMBERBSD_HOST_MODE:Uno} == "yes"
pkg/Makefile:TOOL= ${EMBERBSD_HOST_CC:Q}
pkg/Makefile:EMBERBSD_HOST_CC?= /some/cc
pkg/Makefile:.if ${EMBERBSD_HOST_CMD:Uno} == "yes"
pkg/Makefile:RUN+= ${EMBERBSD_HOST_CMD}
pkg/producer.py:environment['EMBERBSD_HOST_RESULT'] = native.tool('node')
pkg/producer.py:command = os.environ.get('EMBERBSD_HOST_SCRIPT')
pkg/run.sh:"$EMBERBSD_HOST_TOOL"
FIXTURE
)
[ "$sample" = 'EMBERBSD_HOST_CC
EMBERBSD_HOST_CMD
EMBERBSD_HOST_SCRIPT
EMBERBSD_HOST_TOOL' ] || { echo "FAIL: host setting classification: $sample" >&2; exit 1; }

found=$(grep -rHE 'EMBERBSD_[A-Z0-9_]*HOST[A-Z0-9_]*' "$tree" | host_settings)
status=0
for name in $found; do
    printf '%s\n' "$allowed" | grep -Fqx "$name" && continue
    echo "FAIL: new build-host path setting $name; add a native TOOL_DEPENDS package instead:" >&2
    grep -rlF "$name" "$tree" | sed 's/^/  /' >&2
    status=1
done
for name in $allowed; do
    printf '%s\n' "$found" | grep -Fqx "$name" && continue
    echo "FAIL: $name is no longer used; remove it from the allowed list and lower max" >&2
    status=1
done
[ "$status" = 0 ] || exit 1
echo "PASS: recipes use only the $max remaining EMBERBSD_*HOST* settings"
