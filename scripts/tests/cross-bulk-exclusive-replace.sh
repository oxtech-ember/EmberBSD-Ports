#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). pkgsrc replace (pkg_add -U) deletes the
# files of the installed package before it adds the new ones. When
# scripts/cross-bulk.sh replaced libffi in the native prefix while a target
# build ran, that build's compiler wrapper, a tool linked with the native
# libffi, failed with "Library not loaded: .../lib/libffi.8.dylib". build
# must keep a replacement away from readers of the same prefix. The test runs four jobs at once: two target
# builds, an older native libffi to replace and an older target perl in the
# sysroot to replace; a build or a replace that sees another replace at
# work records an overlap.
# Usage: cross-bulk-exclusive-replace.sh NEW_OUTPUT
set -eu
[ "$#" = 1 ] || { echo 'Usage: cross-bulk-exclusive-replace.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2 ;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
for p in t/a t/b t/x l/libffi l/perl; do mkdir -p "$out/tree/$p"; done
mkdir -p "$out/packages/All" "$out/work" "$out/native-db" "$out/target-db" "$out/vars" "$out/active" "$out/tmp"
TMPDIR=$out/tmp
export TMPDIR
: > "$out/native-db/libffi-3.5"
: > "$out/target-db/perl-5.44.0nb9"
: > "$out/overlaps"
# vars/PKG.MODE.VARNAME holds a value; a missing file is empty.
v() { printf '%s\n' "$4" > "$out/vars/$1.$2.$3"; }
v a target PKGNAME a-1.0
v b target PKGNAME b-1.0
v x target PKGNAME x-1.0
v x target TOOL_DEPENDS 'libffi>=3.5nb1:../../l/libffi'
v libffi native PKGNAME libffi-3.5nb1
v perl target PKGNAME perl-5.44.0nb10
# pkg_info -K DB -e PATTERN for BASE and BASE>=VERSION patterns.
cat > "$out/pkg_info" <<'WRAP'
#!/bin/sh
db=$2 pattern=$4
# -q -Q PROVIDES: the packages provide no shared library.
[ "$3" != -q ] || exit 0
case "$pattern" in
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
# A build or a replace takes three seconds; it looks for the work of others
# ten times meanwhile.
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
dir= target= varname= varnames= mode=target
for a in "\$@"; do echo "\$a"; done | tr '\n' ' ' >> \$out/calls; echo >> \$out/calls
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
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
        PKGFILE) echo \$out/packages/All/\$(cat \$out/vars/\$pkg.\$mode.PKGNAME).tgz ;;
        *) cat \$out/vars/\$pkg.\$mode.\$1 2> /dev/null || echo ;;
    esac
}
db=\$out/target-db
[ \$mode = target ] || db=\$out/native-db
# work KIND: be at work for three seconds and record another job's replace.
work() {
    : > \$out/active/\$pkg.\$1
    i=0
    while [ \$i -lt 10 ]; do
        for f in \$out/active/*; do
            [ "\$f" != \$out/active/\$pkg.\$1 ] || continue
            case "\$1 \$f" in
                replace\ *|*.replace) echo "\$pkg \$1 with \${f##*/}" >> \$out/overlaps ;;
            esac
        done
        sleep 0.3
        i=\$((i + 1))
    done
    case "\$pkg.\$1" in
        a.build|b.build)
            while [ ! -f "\$out/checked-receipt" ] && [ "\$i" -lt 400 ]; do
                sleep 0.05
                i=\$((i + 1))
            done ;;
    esac
    rm -f \$out/active/\$pkg.\$1
}
case "\$target" in
    show-var)
        case "\$varname" in
            EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
            PACKAGES) echo \$out/packages ;;
            PKG_INFO) echo "\$out/pkg_info -K \$db" ;;
            NATIVE_PKG_ADD_CMD) echo \$out/pkg_info ;;
            *) value "\$varname" ;;
        esac ;;
    show-vars) for n in \$varnames; do value \$n; done ;;
    clean) ;;
    package)
        # A leaf is only packaged: its build is the package target.
        work build
        echo \$pkg > \$out/packages/All/\$(value PKGNAME).tgz ;;
    package-install|install)
        name=\$(value PKGNAME)
        for f in \$db/\$(value PKGBASE)-[0-9]*; do
            [ -e "\$f" ] || continue
            echo "pkg_add: A different version of \$name is already installed: \${f##*/}"; exit 1
        done
        work build
        echo \$pkg > \$out/packages/All/\$name.tgz
        : > \$db/\$name ;;
    replace)
        name=\$(value PKGNAME)
        # pkgsrc replace makes the package first when it is not there.
        echo \$pkg > \$out/packages/All/\$name.tgz
        rm -f \$db/\$(value PKGBASE)-[0-9]*
        work replace
        : > \$db/\$name ;;
    *) echo "bmake: don't know how to make \$target. Stop"; exit 2 ;;
esac
WRAP
chmod +x "$out/bmake" "$out/pkg_info"
fail() { echo "FAIL: $*" >&2; exit 1; }
bulk() {
    BMAKE=$ports/scripts/tests/lib/bmake-proxy.sh CROSS_BULK_TEST_REAL_BMAKE=$out/bmake \
        MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=4 CROSS_BULK_JOBS=4 \
        CROSS_BULK_VARS_CACHE=no sh "$ports/scripts/cross-bulk.sh" "$@"
}
printf '%s\n' t/a t/b l/perl t/x > "$out/list"
bulk order "$out/list" "$out/state" > "$out/order.log" 2>&1 || fail "order: $(cat "$out/order.log")"
grep -qx 'l/libffi@native t/x' "$out/state/edges" || fail "t/x does not wait for l/libffi@native: $(cat "$out/state/edges")"
: > "$out/calls"
printf 'l/perl perl-5.44.0nb10 %064d\n' 0 > "$out/state/packaged"
printf 'l/perl previous-failed-attempt\n' > "$out/state/failed"
bulk selected-build "$out/state/order" "$out/state" > "$out/build.log" 2>&1 &
build_pid=$!
archive=$out/packages/All/perl-5.44.0nb10.tgz
digest=$(printf 'perl\n' | shasum -a 256)
expected_row="l/perl perl-5.44.0nb10 ${digest%% *}"
early=no
i=0
while [ "$i" -lt 200 ]; do
    if [ -f "$out/state/run/l_perl.replace" ] && [ -f "$archive" ] &&
        [ -f "$out/active/a.build" ] && [ -f "$out/active/b.build" ] &&
        [ "$(awk '$1 == "l/perl" { print }' "$out/state/packaged")" = "$expected_row" ] &&
        ! grep -q '^l/perl ' "$out/state/done"; then
        early=yes
        break
    fi
    kill -0 "$build_pid" 2>/dev/null || break
    sleep 0.05
    i=$((i + 1))
done
: > "$out/checked-receipt"
wait "$build_pid" || fail "build: $(cat "$out/build.log")"
[ ! -s "$out/state/failed" ] || fail "failed: $(cat "$out/state/failed")"
grep -q '/l/libffi .* replace' "$out/calls" || fail 'the older native libffi was not replaced'
grep -q '/l/perl replace' "$out/calls" || fail 'the older target perl was not replaced'
[ -e "$out/native-db/libffi-3.5nb1" ] && [ -e "$out/target-db/perl-5.44.0nb10" ] ||
    fail "not replaced: $(ls "$out/native-db" "$out/target-db")"
for p in t/a t/b l/perl t/x l/libffi@native; do
    grep -q "^$p " "$out/state/done" || fail "$p not done: $(cat "$out/state/done")"
done
[ ! -s "$out/overlaps" ] || fail "a replace ran with other jobs: $(sort -u "$out/overlaps" | tr '\n' ';')"
final_sha=$(shasum -a 256 "$archive") || fail 'could not hash completed package archive'
final_sha=${final_sha%% *}
grep -qx "l/perl perl-5.44.0nb10 $final_sha" "$out/state/done" ||
    fail "done receipt does not contain the final archive SHA256: $(awk '$1 == "l/perl"' "$out/state/done")"
grep -Fq "$out/tree/l/perl package" "$out/calls" ||
    fail 'stale packaged/failed rows skipped the ordinary package build'
[ "$early" = yes ] || fail "missing unique archive receipt before replacement: $expected_row"
for node in t/a t/b l/perl l/libffi@native t/x; do
    [ "$(grep -Ec "^Package time: $node [a-z-]+ [0-9]+s$" "$out/build.log")" = 1 ] ||
        fail "expected one elapsed worker time for $node"
done

# A target replacement can overlap an independent native build.
sed -n '/^replacement_window()$/,/^}/p; /^ready()$/,/^}/p' "$ports/scripts/cross-bulk.sh" > "$out/window.sh"
(
    . "$out/window.sh"
    run=$out/independent
    mkdir "$run"
    worker_pids='l_perl:1 t_tool@native:2'
    : > "$run/l_perl.replace"
    : > "$run/t_tool@native.reads-target"
    replacement_window
    [ ! -f "$run/l_perl.replacing" ] || fail 'replaced during a target-fed native build'
    [ "$parked" = 1 ] || fail 'a waiting installer still consumes a worker slot'
    rm "$run/t_tool@native.reads-target"
    replacement_window
    [ -f "$run/l_perl.replacing" ] || fail 'target replace waited for an independent native build'
    [ "$parked" = 0 ] || fail 'the active installer needs a worker slot'
    [ "$dispatch" = native ] || fail 'target replacement stopped native dispatch'
    build_edges=$run/edges
    : > "$build_edges"
    : > "$run/status"
    echo t/fed@native > "$run/crossfed"
    printf '%s no\n' t/target t/fed@native t/free@native > "$run/dispatch-order"
    [ "$(ready 1)" = 'R t/free@native no t_free@native ordinary' ] ||
        fail 'wrong ready set during target replace'
    (
        dispatch=all
        printf '%s\n' 't/fed@native no' 't/free@native yes prior' 't/target no' > "$run/dispatch-order"
        [ "$(ready 3)" = 'R t/fed@native no t_fed@native crossfed
R t/free@native yes t_free@native ordinary prior
R t/target no t_target ordinary' ] || fail 'wrong worker key, target access or prior receipt'
    )
    : > "$run/l_other.replace"
    replacement_window
    [ "$parked" = 1 ] && [ "$dispatch" = native ] || fail 'second target installer blocked independent work'
    [ ! -f "$run/l_other.replacing" ] || fail 'two simultaneous target replacements'
    rm "$run/l_other.replace"
    : > "$run/t_tool@native.replace"
    replacement_window
    [ "$dispatch" = none ] && [ ! -f "$run/t_tool@native.replacing" ] ||
        fail 'native replacement raced the target installer'
)

# A parked worker must leave the prefix alone if its scheduler exits.
mkdir "$out/lost-scheduler"
sed -n '/^exclusive()$/,/^}/p' "$ports/scripts/cross-bulk.sh" > "$out/park-worker.sh"
cat >> "$out/park-worker.sh" <<'WORKER'
run=$1
(
    if exclusive parked touch "$run/changed-prefix"; then
        echo installed
    else
        echo stopped
    fi > "$run/outcome"
) &
while [ ! -f "$run/parked.replace" ]; do sleep 0.1; done
WORKER
sh "$out/park-worker.sh" "$out/lost-scheduler"
for attempt in 1 2 3 4 5; do
    [ ! -s "$out/lost-scheduler/outcome" ] || break
    sleep 1
done
if ! grep -qx stopped "$out/lost-scheduler/outcome"; then
    touch "$out/lost-scheduler/parked.replacing"
    fail 'worker still expects a replacement grant from the dead scheduler'
fi
[ ! -e "$out/lost-scheduler/changed-prefix" ] || fail 'orphan replaced a package'
echo 'PASS: a native or target replace runs alone; the other jobs finish first'
