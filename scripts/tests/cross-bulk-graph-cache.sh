#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Check graph reuse against makefile signatures and selected pkgdb inputs.
# One recipe edit and provider-option changes requery only affected nodes.
# Unrelated installs, external includes, removed inputs and changed roots
# follow their own invalidation contracts.
# Usage: cross-bulk-graph-cache.sh NEW_OUTPUT
set -eu
[ "$#" = 1 ] || { echo 'Usage: cross-bulk-graph-cache.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2 ;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
mkdir -p "$out/tree/pkgtools/pkg_install" "$out/tree/mk" \
    "$out/tree/r/one" "$out/tree/r/two" "$out/tree/d/shared" "$out/include"
: > "$out/tree/pkgtools/pkg_install/Makefile"
: > "$out/tree/r/one/Makefile"
: > "$out/tree/r/two/Makefile"
: > "$out/tree/d/shared/Makefile"
printf '%s\n' 'VALUE=1' > "$out/include/standalone.mk"
touch -r "$out/include/standalone.mk" "$out/stamp"
: > "$out/mk.conf"
printf '%s\n' "$out/include/standalone.mk" > "$out/include-list"
printf '%s\n' r/one r/two > "$out/roots"
mkdir -p "$out/target-db" "$out/native-db"
cat > "$out/pkg_info" <<'WRAP'
#!/bin/sh
exit 1
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
if [ "\${CODEX_TOOL_CALL_ID+x}" = x ]; then
    printf '%s\n' "\$CODEX_TOOL_CALL_ID" > "\$out/codex-tool-call-id-leaked"
    exit 99
fi
dir= target= varname= varnames= native=no cache=
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        PBULK_CACHE_DIRECTORY=*) cache=\${1#PBULK_CACHE_DIRECTORY=}; shift ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
        USE_CROSS_COMPILE=no) native=yes; shift ;;
        *=*) shift ;;
        *) target=\$1; shift ;;
    esac
done
pkg=\${dir##*/}
cache_options()
{
    [ "\$pkg" = one ] && [ -n "\$cache" ] || return 0
    mkdir -p "\$cache"
    [ -f "\$cache/build-options.shared" ] && return 0
    options=small
    if [ -r $out/target-db/shared-1.0/+BUILD_INFO ]; then
        options=\$(sed -n 's/^PKG_OPTIONS=//p' $out/target-db/shared-1.0/+BUILD_INFO)
    fi
    printf 'PKG_BUILD_OPTIONS.shared=%s\\n' "\$options" > "\$cache/build-options.shared"
}
if [ "\$target" = show-vars ] && case " \$varnames " in *' PKG_SKIP_REASON '*) true;; *) false;; esac; then
    printf '%s\\n' "\${dir#\$out/tree/}" >> \$out/node-calls
fi
value()
{
    case "\$1" in
        EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
        PKG_INFO) echo "\$out/pkg_info -K \$out/native-db" ;;
        _PKG_DBDIR) echo \$out/target-db ;;
        _HOST_PKG_DBDIR) echo \$out/native-db ;;
        .MAKE.MAKEFILES)
            case "\$dir" in
                */r/two) echo "Makefile \$(cat \$out/include-list)" ;;
                */r/one)
                    cache_options
                    printf '%s %s' "\$dir/Makefile" "\$(cat \$out/include-list)"
                    [ -z "\$cache" ] || printf ' %s' "\$cache/build-options.shared"
                    printf '\\n' ;;
                *) echo "\$dir/Makefile \$(cat \$out/include-list)" ;;
            esac ;;
        .CURDIR) echo \$dir ;;
        PKGBASE) echo \$pkg ;;
        PKGNAME) echo \$pkg-1.0 ;;
        PKG_SKIP_REASON) echo ;;
        DEPENDS)
            case "\$pkg" in
                one)
                    options=small
                    if [ -r $out/target-db/shared-1.0/+BUILD_INFO ]; then
                        options=\$(sed -n 's/^PKG_OPTIONS=//p' $out/target-db/shared-1.0/+BUILD_INFO)
                    fi
                    case "\$options" in
                        large) echo 'shared>=1.0:../../r/two' ;;
                        *) echo 'shared>=1.0:../../d/shared' ;;
                    esac ;;
                *) echo ;;
            esac ;;
        _EMBER_OPTION_INPUTS) [ "\$pkg" = one ] && echo shared || echo ;;
        BUILD_DEPENDS|TOOL_DEPENDS|BOOTSTRAP_DEPENDS|EMBERBSD_TARGET_BUILD_DEPENDS) echo ;;
        *) echo ;;
    esac
}
case "\$target" in
    show-var) value "\$varname" ;;
    show-vars) for v in \$varnames; do value "\$v"; done ;;
    *) exit 0 ;;
esac
WRAP
chmod +x "$out/bmake" "$out/pkg_info"
fail() { echo "FAIL: $*" >&2; exit 1; }
run_order()
{
    : > "$out/node-calls"
    CODEX_TOOL_CALL_ID=${2:-codex-call-a} \
        BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree \
        CROSS_BULK_JOBS=2 CROSS_BULK_VARS_CACHE=yes \
        /bin/sh "$ports/scripts/cross-bulk.sh" order "$out/roots" "$out/state" \
        > "$out/run.log" 2>&1 || { cat "$out/run.log" >&2; fail "order $1"; }
}
queried()
{
    [ -s "$out/node-calls" ] || fail "$1 did not re-query package metadata"
}
run_order cold
queried cold
graph=$out/state/build-options/graph
[ "$(grep -F -c " $out/include/standalone.mk" "$graph/signatures")" = 1 ] ||
    fail 'shared input must have one recorded signature'
grep -F -q " $out/tree/r/two/Makefile" "$graph/signatures" ||
    fail 'relative makefile lost its package directory'
# Neither installing an unrelated package nor editing one recipe
# invalidates the make variables of another node.
mkdir "$out/target-db/unrelated-1.0" "$out/native-db/unrelated-1.0"
echo PKG_OPTIONS=other > "$out/target-db/unrelated-1.0/+BUILD_INFO"
touch "$out/target-db/pkgdb.byfile.db"
run_order unrelated-install
[ ! -s "$out/node-calls" ] || fail 'unrelated install queried the graph'
grep -q 'Reused dependency graph' "$out/run.log" || fail 'unrelated install discarded the graph'
mkdir "$out/target-db/shared-1.0"
echo PKG_OPTIONS=small > "$out/target-db/shared-1.0/+BUILD_INFO"
run_order provider-installed
[ "$(cat "$out/node-calls")" = r/one ] || fail 'provider install re-queried unrelated nodes'
grep -qFx 'd/shared r/one' "$out/state/edges" || fail 'small provider options changed the graph'
echo PKG_OPTIONS=large > "$out/target-db/shared-1.0/+BUILD_INFO"
run_order provider-options-updated
[ "$(cat "$out/node-calls")" = r/one ] || fail 'provider option update re-queried unrelated nodes'
grep -qFx 'r/two r/one' "$out/state/edges" || fail 'updated provider options did not change the graph'
echo PKGNAME=shared-1.0 > "$out/target-db/shared-1.0/+BUILD_INFO"
run_order provider-options-removed
[ "$(cat "$out/node-calls")" = r/one ] || fail 'provider option removal re-queried unrelated nodes'
grep -qFx 'd/shared r/one' "$out/state/edges" || fail 'removed provider options did not restore defaults'
echo '# provider option source changed' >> "$out/tree/d/shared/Makefile"
run_order provider-recipe-edit
sort "$out/node-calls" > "$out/node-calls.sorted"
printf '%s\n' d/shared r/one > "$out/node-calls.expected"
cmp -s "$out/node-calls.sorted" "$out/node-calls.expected" ||
    fail 'provider recipe edit did not refresh its option consumers precisely'
grep -qFx 'd/shared r/one' "$out/state/edges" || fail 'provider recipe edit retained stale options'
echo '# one recipe' >> "$out/tree/r/one/Makefile"
run_order single-edit
[ "$(cat "$out/node-calls")" = r/one ] || fail 'one edit re-queried other packages'
# A partial refresh can change or remove node records. The completed graph
# must validate the inputs from its own parse, independent of later records.
rm -f "$out/state/vars/"*.sig
run_order warm
[ ! -s "$out/node-calls" ] || fail 'unchanged graph queried package metadata'
grep -q 'Reused dependency graph' "$out/run.log" || fail 'unchanged graph was not reused'

# A caller-assigned invocation ID is not part of the bmake environment or key.
run_order changed-tool-call-id codex-call-b
[ ! -s "$out/node-calls" ] || fail 'a changed tool-call ID queried package metadata'
grep -q 'Reused dependency graph' "$out/run.log" || fail 'a changed tool-call ID discarded the graph'
[ ! -e "$out/codex-tool-call-id-leaked" ] || fail 'the tool-call ID reached bmake'

# A partial cache cannot authorize a hit. No per-node cache is left here.
: > "$graph/paths"
run_order interrupted
queried interrupted

# A checkout or editor can restore the original modification time.
printf '%s\n' 'VALUE=2' > "$out/include/standalone.mk"
touch -r "$out/stamp" "$out/include/standalone.mk"
run_order restored-mtime
queried restored-mtime

# A new hacks.mk changes the package directory signature.
: > "$out/tree/r/one/hacks.mk"
run_order added-hacks
queried added-hacks

# This include is outside pkgsrc/mk and outside the package directories.
printf '%s\n' '# changed' >> "$out/include/standalone.mk"
run_order changed-external-include
queried changed-external-include

rm "$out/include/standalone.mk"
run_order removed-external-include
queried removed-external-include

# The exact root list is part of the graph key.
printf '%s\n' r/two > "$out/roots"
run_order changed-roots
queried changed-roots
[ "$(cat "$out/state/order")" = r/two ] || fail 'root change retained the previous graph'
echo 'PASS: graph reuse validates provider options, single edits, includes and roots'
