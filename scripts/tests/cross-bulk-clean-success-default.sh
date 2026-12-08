#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). A successful package's WRKDIR is retired by
# default: its object files are not kept once the package is installed and
# archived. The trash a build filled is empty when the build returns, also
# for the package that finished last. A failed package keeps its WRKDIR for
# diagnosis, and CROSS_BULK_CLEAN_SUCCESS=no keeps successful WRKDIRs.
# Usage: cross-bulk-clean-success-default.sh NEW_OUTPUT
set -eu
[ "$#" = 1 ] || { echo 'Usage: cross-bulk-clean-success-default.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2 ;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
mkdir -p "$out/tree/t/ok" "$out/tree/t/fail" "$out/tree/t/keep" "$out/packages/All" "$out/work"
cat > "$out/pkg_info" <<'WRAP'
#!/bin/sh
exit 1
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
dir= target= varname= varnames= packages=\$out/packages
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
        PACKAGES=*) packages=\${1#PACKAGES=}; shift ;;
        *=*) shift ;;
        *) target=\$1; shift ;;
    esac
done
pkg=\${dir##*/}
w=\$out/work/\$pkg
case "\$target" in
    show-var)
        case "\$varname" in
            EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
            PACKAGES) echo \$out/packages ;;
            PKG_INFO|NATIVE_PKG_ADD_CMD) echo \$out/pkg_info ;;
            WRKOBJDIR) echo \$out/work ;;
            *) echo ;;
        esac ;;
    show-vars)
        for v in \$varnames; do
            case "\$v" in
                PKGNAME) echo \$pkg-1.0 ;;
                PKGVERSION_NOREV) echo 1.0 ;;
                WRKDIR) echo \$w ;;
                PKGBASE) echo \$pkg ;;
                PKGFILE) echo \$packages/All/\$pkg-1.0.tgz ;;
                *) echo ;;
            esac
        done ;;
    clean) rm -rf \$w ;;
    install|package-install)
        mkdir -p \$w/obj; : > \$w/obj/file.o
        [ \$pkg != fail ] || exit 1
        mkdir -p \$packages/All
        : > \$packages/All/\$pkg-1.0.tgz ;;
    *) echo "unknown target \$target" >&2; exit 2 ;;
esac
WRAP
chmod +x "$out/pkg_info" "$out/bmake"
fail() { echo "FAIL: $*" >&2; exit 1; }
run() # STATE PKGPATH [VAR=VALUE...]
{
    state=$1 path=$2
    shift 2
    mkdir "$state"
    printf '%s\n' "$path" > "$state/order"
    printf '%s\n' "$path $path" > "$state/edges"
    env -u CROSS_BULK_CLEAN_SUCCESS \
        BMAKE=$ports/scripts/tests/cross-bulk-bmake-proxy.sh CROSS_BULK_TEST_REAL_BMAKE=$out/bmake \
        MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=1 CROSS_BULK_JOBS=1 \
        CROSS_BULK_VARS_CACHE=no "$@" \
        sh "$ports/scripts/cross-bulk.sh" build "$state/order" "$state" > "$state.log" 2>&1
}
run "$out/ok-state" t/ok || fail "default build: $(cat "$out/ok-state.log")"
grep -q '^t/ok ok-1.0 ' "$out/ok-state/done" || fail "t/ok not done: $(cat "$out/ok-state/done")"
[ -f "$out/packages/All/ok-1.0.tgz" ] || fail 'the package archive is missing'
[ ! -e "$out/work/ok" ] || fail 'a successful WRKDIR was kept by default'
[ -d "$out/work/.cross-bulk-trash" ] || fail 'no trash directory'
[ -z "$(ls -A "$out/work/.cross-bulk-trash")" ] ||
    fail "the build returned with a full trash: $(ls -A "$out/work/.cross-bulk-trash" | tr '\n' ' ')"
rc=0
run "$out/fail-state" t/fail || rc=$?
[ "$rc" = 1 ] || fail "failed build exited $rc, expected 1: $(cat "$out/fail-state.log")"
[ -f "$out/work/fail/obj/file.o" ] || fail 'a failed WRKDIR was removed'
run "$out/keep-state" t/keep CROSS_BULK_CLEAN_SUCCESS=no || fail "opt-out build: $(cat "$out/keep-state.log")"
[ -f "$out/work/keep/obj/file.o" ] || fail 'CROSS_BULK_CLEAN_SUCCESS=no removed a successful WRKDIR'
echo 'PASS: successful WRKDIRs are retired by default and the trash is empty when the build returns; failed WRKDIRs and the opt-out keep theirs'
