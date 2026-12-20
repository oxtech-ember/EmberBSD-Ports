#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). scripts/cross-bulk.sh counts a native
# node as present only when the native prefix has its package at the
# version that the tree builds or newer. A normal retry also preserves
# a compatible work directory and uses the selected host Python. The native prefix of the test has
# sqlite3-3.54.1, older than the tree's sqlite3-3.54.1nb1, clang-23.1.4nb11,
# newer than the tree's clang-23.1.4nb9, and m4-1.4.21nb1, the tree's own
# version. Order must walk the tools of s/sqlite3@native and leave the
# other two as leaves; build must replace sqlite3 (pkgsrc replace keeps
# its dependents registered) and must not build clang or m4.
# Usage: cross-bulk-native-version.sh NEW_OUTPUT
set -eu
[ "$#" = 1 ] || { echo 'Usage: cross-bulk-native-version.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2 ;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
for p in t/a s/sqlite3 c/clang m/m4 d/tclsh e/cmake pkgtools/pkg_install; do
    mkdir -p "$out/tree/$p"
    : > "$out/tree/$p/Makefile"
done
mkdir -p "$out/packages/All" "$out/work/sqlite3/native" "$out/native-db" "$out/vars" "$out/sdk/scripts"
ln -s "${CROSS_BULK_TEST_SDK_SOURCE:?set selected SDK source}/src" "$out/sdk/src"
ln -s "$CROSS_BULK_TEST_SDK_SOURCE/scripts/prefix-lock.py" "$out/sdk/scripts/prefix-lock.py"
rmdir "$out/work/sqlite3/native"
printf "print(1)\n" > "$out/sdk/scripts/resolve-jobs.py"
: > "$out/native-db/sqlite3-3.54.1"
: > "$out/native-db/clang-23.1.4nb11"
: > "$out/native-db/m4-1.4.21nb1"
# vars/PKG.MODE.VARNAME holds a value; a missing file is empty.
v() { printf '%s\n' "$4" > "$out/vars/$1.$2.$3"; }
v a target PKGNAME a-1.0
v a target TOOL_DEPENDS 'sqlite3>=3.54.1nb1:../../s/sqlite3 clang>=23.1.4nb9:../../c/clang m4>=1.4:../../m/m4'
v sqlite3 native PKGNAME sqlite3-3.54.1nb1
v sqlite3 native TOOL_DEPENDS 'tclsh>=1:../../d/tclsh'
v clang native PKGNAME clang-23.1.4nb9
v clang native TOOL_DEPENDS 'cmake>=1:../../e/cmake'
v m4 native PKGNAME m4-1.4.21nb1
v m4 native TOOL_DEPENDS 'cmake>=1:../../e/cmake'
v tclsh native PKGNAME tclsh-1.0
v cmake native PKGNAME cmake-1.0
# pkg_info -K DB -e PATTERN for BASE and BASE>=VERSION patterns.
cat > "$out/pkg_info" <<'WRAP'
#!/bin/sh
db=$2 pattern=$4
# -q -Q PROVIDES: the packages provide no shared library.
[ "$3" != -q ] || exit 0
case "$pattern" in
    clang-23.1.4nb9) [ -f "$db/$pattern" ] || exit 1; echo "$pattern"; exit 0 ;;
    *'>='*) base=${pattern%%>=*} want=${pattern#*>=} ;;
    *) base=$pattern want= ;;
esac
for f in "$db/$base"-[0-9]*; do
    [ -e "$f" ] || continue
    have=${f##*/}; have=${have#"$base"-}
    [ -z "$want" ] && { echo "${f##*/}"; exit 0; }
    [ "$(printf '%s\n%s\n' "$want" "$have" | sort -V | tail -n 1)" = "$have" ] && { echo "${f##*/}"; exit 0; }
done
exit 1
WRAP
cat > "$out/pkg_add" <<'WRAP'
#!/bin/sh
# pkgsrc supplies -D on replace. Without it pkg_add checks installed users.
out=${0%/*}
printf '%s\n' "$@" > "$out/install-args"
for arg do [ "$arg" != -D ] || exit 0; done
[ ! -f "$out/external-exact" ] || { echo 'Dependency of external-1.0 cannot be satisfied' >&2; exit 1; }
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
dir= target= varname= varnames= mode=target
for a in "\$@"; do echo "\$a"; done | tr '\n' ' ' >> \$out/calls; echo >> \$out/calls
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        -V) varnames="\$varnames \$2"; target=query; shift 2 ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
        NATIVE_PKG_ADD_CMD=*) pkg_add=\${1#NATIVE_PKG_ADD_CMD=}; shift ;;
        USE_CROSS_COMPILE=no) mode=native; shift ;;
        *=*) shift ;;
        *) target=\$1; shift ;;
    esac
done
pkg=\${dir##*/}
value() {
    case "\$1" in
        PKGBASE) sed 's/-[0-9][^-]*\$//' \$out/vars/\$pkg.\$mode.PKGNAME ;;
        WRKDIR) echo \$out/work/\$pkg/\$mode ;;
        WRKOBJDIR) echo \$out/work ;;
        PKGFILE) echo \$out/packages/All/\$(cat \$out/vars/\$pkg.\$mode.PKGNAME).tgz ;;
        PKGVERSION_NOREV) sed -E 's/^.*-([0-9][^n]*)(nb[0-9]+)?$/\1/' \$out/vars/\$pkg.\$mode.PKGNAME ;;
        .CURDIR) echo \$dir ;;
        .MAKE.MAKEFILES) echo \$dir/Makefile ;;
        _PKG_DBDIR) echo \$out/target-db ;;
        _HOST_PKG_DBDIR) echo \$out/native-db ;;
        EMBERBSD_HOST_PYTHON) echo "${TEST_PYTHON:?}" ;;
        EMBERBSD_SDK_SOURCE) echo "\$out/sdk" ;;
        *) cat \$out/vars/\$pkg.\$mode.\$1 2> /dev/null || echo ;;
    esac
}
case "\$target" in
    query)
        for field in \$varnames; do
            case "\$field" in
                '\${USE_TOOLS}') echo ;;
                '\${WRKDIR}') value WRKDIR ;;
                '\${_COOKIE.tools}') echo "\$(value WRKDIR)/.tools_done" ;;
                *) exit 2 ;;
            esac
        done ;;
    show-var)
        case "\$varname" in
            EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
            PACKAGES) echo \$out/packages ;;
            PKG_INFO) echo "\$out/pkg_info -K \$out/native-db" ;;
            NATIVE_PKG_ADD_CMD) echo \$out/pkg_add ;;
            *) value "\$varname" ;;
        esac ;;
    show-vars) for n in \$varnames; do value \$n; done ;;
    clean) ;;
    # build makes the package of a node to replace first (see exclusive); a
    # target leaf is only packaged.
    package) mkdir -p \$out/packages/All; echo \$pkg > \$out/packages/All/\$(value PKGNAME).tgz ;;
    install|replace)
        name=\$(value PKGNAME)
        if [ \$target = replace ] && [ \$pkg = clang ]; then
            \$pkg_add -K "\$out/native-db" -U -D "\$out/\$name.tgz" || exit 1
        fi
        if [ \$target = install ] && ls \$out/native-db/\$(value PKGBASE)-[0-9]* > /dev/null 2>&1; then
            echo "\$name: an older version is already installed"; exit 1
        fi
        rm -f \$out/native-db/\$(value PKGBASE)-[0-9]*
        : > \$out/native-db/\$name ;;
    package-install)
        mkdir -p \$out/packages/All; echo \$pkg > \$out/packages/All/\$(value PKGNAME).tgz ;;
    *) echo "bmake: don't know how to make \$target. Stop"; exit 2 ;;
esac
WRAP
chmod +x "$out/bmake" "$out/pkg_info" "$out/pkg_add"
fail() { echo "FAIL: $*" >&2; exit 1; }
bulk() {
    BMAKE=$ports/scripts/tests/lib/bmake-proxy.sh CROSS_BULK_TEST_REAL_BMAKE=$out/bmake \
        MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=1 CROSS_BULK_JOBS=1 \
        CROSS_BULK_VARS_CACHE="$cache_queries" CROSS_BULK_TEST_HOST_PYTHON="$TEST_PYTHON" CROSS_BULK_TEST_SDK_SOURCE="$out/sdk" sh "$ports/scripts/cross-bulk.sh" "$@"
}
cache_queries=no
echo t/a > "$out/list"
bulk order "$out/list" "$out/state" > "$out/order.log" 2>&1 || fail "order: $(cat "$out/order.log")"
grep -qx 'd/tclsh@native s/sqlite3@native' "$out/state/edges" ||
    fail 'order kept s/sqlite3@native a leaf although the native prefix has the older sqlite3-3.54.1'
! grep -q 'e/cmake@native' "$out/state/edges" ||
    fail 'order walked the tools of a native node whose installed package is current or newer'
: > "$out/calls"
bulk build "$out/state/order" "$out/state" > "$out/build.log" 2>&1 || fail "build: $(cat "$out/build.log")"
[ -e "$out/native-db/sqlite3-3.54.1nb1" ] && [ ! -e "$out/native-db/sqlite3-3.54.1" ] ||
    fail "the older native sqlite3 counted as done: $(ls "$out/native-db")"
grep -q '/s/sqlite3 .* replace' "$out/calls" || fail 'sqlite3 was not replaced with pkgsrc replace'
[ -e "$out/native-db/clang-23.1.4nb11" ] || fail 'the newer native clang was replaced'
! grep -Eq '/(c/clang|m/m4) .* (install|replace)' "$out/calls" || fail 'a current native node was built'
grep -q '^s/sqlite3@native ' "$out/state/done" || fail "s/sqlite3@native not done: $(cat "$out/state/done")"
# A second consumer adds a stricter incoming requirement after the loose
# root. Its installed newer clang must no longer elide clang's build tools.
v a target TOOL_DEPENDS 'clang>=23.1.4nb9:../../c/clang tclsh>=1:../../d/tclsh'
v tclsh native DEPENDS 'clang-23.1.4nb9:../../c/clang'
cache_queries=yes
bulk order "$out/list" "$out/state" > "$out/exact-order.log" 2>&1 || fail "$(cat "$out/exact-order.log")"
grep -qx 'e/cmake@native c/clang@native' "$out/state/edges" || fail 'late exact constraint did not reopen clang'
cp "$out/state/edges" "$out/expected-edges"
bulk order "$out/list" "$out/state" > "$out/repeat-order.log" 2>&1 || fail "$(cat "$out/repeat-order.log")"
grep -q 'Reused dependency graph' "$out/repeat-order.log" || fail 'reopened node disabled graph reuse'
cmp "$out/expected-edges" "$out/state/edges" || fail 'reuse lost an edge after reopening clang'
cache_queries=no
# Protect a consumer outside the order, and reject an incompatible recipe
# before invoking pkgsrc replace. Removing that conflict allows the downgrade.
touch "$out/external-exact"
if bulk build "$out/state/order" "$out/state" > "$out/external.log" 2>&1; then fail 'broke external dependency'; fi
grep -q external-1.0 "$out/state/logs/c_clang@native.log" || fail 'missing external consumer diagnostic'
[ -f "$out/native-db/clang-23.1.4nb11" ] || fail 'lost the original native tool'
printf '%s\n' -K "$out/native-db" -U "$out/clang-23.1.4nb9.tgz" > "$out/expected-args"
cmp "$out/install-args" "$out/expected-args" || fail 'incorrect strict pkg_add arguments'
rm "$out/external-exact" "$out/install-args"
v tclsh native DEPENDS 'clang-23.1.4nb10:../../c/clang'
bulk order "$out/list" "$out/state" > "$out/unsatisfied-order.log" 2>&1 || fail "$(cat "$out/unsatisfied-order.log")"
if bulk build "$out/state/order" "$out/state" > "$out/unsatisfied.log" 2>&1; then fail 'installed unsatisfying recipe'; fi
grep -q 'cannot satisfy clang-23.1.4nb10' "$out/state/logs/c_clang@native.log" || fail 'missing recipe conflict diagnostic'
[ ! -f "$out/install-args" ] && [ -f "$out/native-db/clang-23.1.4nb11" ] || fail 'mutated prefix on recipe conflict'
# The same unmet late edge must reject an upgrade and a first installation
# before either one reaches pkgsrc's install or replace target.
mv "$out/native-db/clang-23.1.4nb11" "$out/native-db/clang-23.1.4nb8"
if bulk build "$out/state/order" "$out/state" > "$out/upgrade-conflict.log" 2>&1; then fail 'upgraded to an unsatisfying recipe'; fi
[ -f "$out/native-db/clang-23.1.4nb8" ] && [ ! -f "$out/install-args" ] || fail 'mutated native prefix on upgrade conflict'
rm "$out/native-db/clang-23.1.4nb8"
if bulk build "$out/state/order" "$out/state" > "$out/fresh-conflict.log" 2>&1; then fail 'installed an unsatisfying fresh recipe'; fi
[ ! -f "$out/native-db/clang-23.1.4nb9" ] || fail 'fresh install left an unsatisfying tool'
touch "$out/native-db/clang-23.1.4nb11"
v tclsh native DEPENDS 'clang-23.1.4nb9:../../c/clang'
bulk order "$out/list" "$out/state" > "$out/reorder.log" 2>&1 || fail "$(cat "$out/reorder.log")"
bulk build "$out/state/order" "$out/state" > "$out/downgrade.log" 2>&1 || fail "$(cat "$out/downgrade.log")"
[ -f "$out/native-db/clang-23.1.4nb9" ] && [ ! -f "$out/native-db/clang-23.1.4nb11" ] || fail 'allowed downgrade did not install'
echo 'PASS: native selection and replacement preserve graph constraints and registered consumers'
