#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Check graph reuse against the same makefile signatures as the node cache:
# package-local additions, included files outside pkgsrc, removed inputs, and
# changed roots all invalidate reuse.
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
dir= target= varname= varnames= native=no
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
        USE_CROSS_COMPILE=no) native=yes; shift ;;
        *=*) shift ;;
        *) target=\$1; shift ;;
    esac
done
pkg=\${dir##*/}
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
                *) echo "\$dir/Makefile \$(cat \$out/include-list)" ;;
            esac ;;
        .CURDIR) echo \$dir ;;
        PKGBASE) echo \$pkg ;;
        PKGNAME) echo \$pkg-1.0 ;;
        PKG_SKIP_REASON) echo ;;
        DEPENDS) echo ;;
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
# A partial refresh can change or remove node records. The completed graph
# must validate the inputs from its own parse, independent of later records.
rm -f "$out/state/vars/"*.sig
run_order warm
[ ! -s "$out/node-calls" ] || fail 'unchanged graph queried package metadata'
grep -q 'Reused dependency graph' "$out/run.log" || fail 'unchanged graph was not reused'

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
echo 'PASS: graph reuse validates package, external include, removed input and root signatures'
