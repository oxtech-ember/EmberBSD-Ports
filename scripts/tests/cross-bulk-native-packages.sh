#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Both commands install native dependencies.
# Only selected-build installs the leaves. The target package t/x and its
# native node t/x@native have the same PKGNAME, and
# pkgsrc writes the binary package of either to PACKAGES/All. The
# recording bmake writes the mode into that file, as OPSYS in +BUILD_INFO
# would tell. The target package is built first; after the native node the
# target repository must still hold the target package, with the checksum
# that STATE/done recorded, and the native package must be in its own
# repository (PACKAGES-native), with its own checksum in STATE/done.
# Usage: cross-bulk-native-packages.sh NEW_OUTPUT
set -eu
[ "$#" = 1 ] || { echo 'Usage: cross-bulk-native-packages.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2 ;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
mkdir -p "$out/tree/t/x" "$out/tree/t/dep" "$out/packages/All" "$out/work" "$out/target-db" "$out/native-db"
cat > "$out/pkg_add" <<WRAP
#!/bin/sh
: > "\$2/\$3-1.0"
WRAP
# pkg_info -K DB -e PATTERN prints the installed name, as pkgsrc does.
cat > "$out/pkg_info" <<WRAP
#!/bin/sh
db= pattern= list=
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -K) db=\$2; shift 2 ;;
        -e) pattern=\$2; shift 2 ;;
        -f) list=\$2; shift 2 ;;
        *) shift ;;
    esac
done
[ -n "\$db" ] || exit 1
# pkg_info -f prints a header line and the packing list of an archive file or
# of an installed package. This fixture keeps the list in the file itself.
if [ -n "\$list" ]; then
    if [ -f "\$list" ]; then file=\$list; else file=\$db/\$list; fi
    [ -f "\$file" ] || exit 1
    echo "Information for \$list:"
    cat "\$file"
    # A line FAIL makes pkg_info fail after it printed a list. A line SWAP
    # replaces the archive after pkg_info read it, as a concurrent job could.
    if grep -qx SWAP "\$file" && [ -f "\$list" ]; then
        echo other > "\$list.new" && mv "\$list.new" "\$list"
    fi
    ! grep -qx FAIL "\$file" || exit 1
    exit 0
fi
for installed in "\$db"/*; do
    [ -f "\$installed" ] || continue
    name=\${installed##*/}
    base=\${name%%-*}
    case "\$pattern" in
        "\$name"|"\$base"*) echo "\$name"; exit 0 ;;
    esac
done
exit 1
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
echo "\$*" >> \$out/calls
dir= target= varname= varnames= add= mode=target packages=\$out/packages
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
        NATIVE_PKG_ADD_CMD=*) add=\${1#NATIVE_PKG_ADD_CMD=}; shift ;;
        USE_CROSS_COMPILE=no) mode=native; shift ;;
        PACKAGES=*) packages=\${1#PACKAGES=}; shift ;;
        *=*) shift ;;
        *) target=\$1; shift ;;
    esac
done
pkg=\${dir##*/}
case "\$target" in
    show-var)
        case "\$varname" in
            EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
            PACKAGES) echo \$out/packages ;;
            PKG_INFO)
                if [ \$mode = native ]; then echo "\$out/pkg_info -K \$out/native-db";
                else echo "\$out/pkg_info -K \$out/target-db"; fi ;;
            NATIVE_PKG_ADD_CMD) echo \$out/pkg_add ;;
            *) echo ;;
        esac ;;
    show-vars)
        work=\$out/work/\$pkg/work
        [ \$mode = native ] || work=\$work.target
        for v in \$varnames; do
            case "\$v" in
                PKGNAME) echo "\$pkg-1.0" ;;
                WRKDIR) echo "\$work" ;;
                PKGBASE) echo "\$pkg" ;;
                PKGFILE) echo "\$packages/All/\$pkg-1.0.tgz" ;;
                *) echo ;;
            esac
        done ;;
    clean) ;;
    package)
        mkdir -p \$packages/All
        echo \$mode > \$packages/All/\$pkg-1.0.tgz ;;
    package-install|install)
        mkdir -p \$packages/All
        echo \$mode > \$packages/All/\$pkg-1.0.tgz
        if [ \$mode = native ]; then : > \$out/native-db/\$pkg-1.0; else \$add -K \$out/target-db \$pkg; fi ;;
    *) echo "bmake: don't know how to make \$target. Stop"; exit 2 ;;
esac
WRAP
chmod +x "$out/bmake" "$out/pkg_add" "$out/pkg_info"
fail() { echo "FAIL: $*" >&2; exit 1; }
for action in build selected-build; do
    state=$out/$action-state
    mkdir "$state"
    printf '%s\n' 't/x t/x' 't/x@native t/x@native' 't/dep@native t/dep@native' 't/dep@native t/x' > "$state/edges"
    printf '%s\n' t/dep@native t/x t/x@native > "$state/order"
    rm -f "$out/native-db/dep-1.0" "$out/native-db/x-1.0" "$out/target-db/x-1.0"
    : > "$out/calls"
    BMAKE=$ports/scripts/tests/lib/bmake-proxy.sh CROSS_BULK_TEST_REAL_BMAKE=$out/bmake \
        MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=1 CROSS_BULK_JOBS=1 \
        sh "$ports/scripts/cross-bulk.sh" "$action" "$state/order" "$state" > "$out/$action.log" 2>&1 ||
        fail "$action: $(cat "$out/$action.log")"
    grep -q '^t/x@native ' "$state/done" || fail "$action did not package t/x@native"
    grep -q '^t/dep@native ' "$state/done" || fail "$action did not package t/dep@native"
    [ -f "$out/native-db/dep-1.0" ] || fail "$action did not install the native dependency needed by t/x"
    if [ "$action" = build ]; then
        [ ! -f "$out/native-db/x-1.0" ] || fail 'build installed the final native leaf t/x@native'
        [ ! -f "$out/target-db/x-1.0" ] || fail 'build installed the final target leaf t/x'
    else
        [ -f "$out/native-db/x-1.0" ] || fail 'selected-build did not install t/x@native'
        [ -f "$out/target-db/x-1.0" ] || fail 'selected-build did not install t/x'
    fi
    [ "$(cat "$out/packages/All/x-1.0.tgz")" = target ] ||
        fail "$action replaced the target archive with the native package"
    digest=$(shasum -a 256 "$out/packages/All/x-1.0.tgz" | cut -d ' ' -f 1)
    grep -qxF "t/x x-1.0 $digest" "$state/done" ||
        fail "$action recorded a different target checksum in STATE/done"
    [ "$(cat "$out/packages-native/All/x-1.0.tgz" 2> /dev/null)" = native ] ||
        fail "$action did not keep the native archive in PACKAGES-native/All"
    # A native root has the same checksum receipt as a target root. The row
    # for the target package of the same PKGNAME keeps the target checksum.
    for native_name in dep-1.0:t/dep x-1.0:t/x; do
        digest=$(shasum -a 256 "$out/packages-native/All/${native_name%%:*}.tgz" | cut -d ' ' -f 1)
        grep -qxF "${native_name#*:}@native ${native_name%%:*} $digest" "$state/done" ||
            fail "$action did not record the native archive checksum of ${native_name#*:}@native"
    done
done
# A current native tool that the run does not rebuild gets a receipt only when
# its archive is the installed package. The fixture archive lists "native".
# The other cases are not matches: pkg_info fails after it printed a list,
# the archive is a link, and the archive is replaced during the check.
for case_name in match differs missing pkg-info-fails symlink replaced; do
    state=$out/$case_name-state
    mkdir "$state"
    printf '%s\n' 't/dep@native t/dep@native' > "$state/edges"
    printf '%s\n' t/dep@native > "$state/order"
    echo native > "$out/packages-native/All/dep-1.0.tgz"
    echo native > "$out/native-db/dep-1.0"
    [ "$case_name" != differs ] || echo other > "$out/native-db/dep-1.0"
    case $case_name in
        pkg-info-fails) printf 'native\nFAIL\n' | tee "$out/packages-native/All/dep-1.0.tgz" > "$out/native-db/dep-1.0" ;;
        replaced) printf 'native\nSWAP\n' | tee "$out/packages-native/All/dep-1.0.tgz" > "$out/native-db/dep-1.0" ;;
        symlink)
            rm "$out/packages-native/All/dep-1.0.tgz"
            echo native > "$out/real-dep.tgz"
            ln -s "$out/real-dep.tgz" "$out/packages-native/All/dep-1.0.tgz" ;;
    esac
    [ "$case_name" != missing ] || rm "$out/packages-native/All/dep-1.0.tgz"
    : > "$out/calls"
    BMAKE=$ports/scripts/tests/lib/bmake-proxy.sh CROSS_BULK_TEST_REAL_BMAKE=$out/bmake \
        MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=1 CROSS_BULK_JOBS=1 \
        sh "$ports/scripts/cross-bulk.sh" build "$state/order" "$state" > "$out/$case_name.log" 2>&1 ||
        fail "$case_name: $(cat "$out/$case_name.log")"
    ! grep -Eq ' (package|install|replace|package-install)( |$)' "$out/calls" ||
        fail "$case_name rebuilt a current native package"
    if [ "$case_name" = match ]; then
        digest=$(shasum -a 256 "$out/packages-native/All/dep-1.0.tgz" | cut -d ' ' -f 1)
        grep -qxF "t/dep@native dep-1.0 $digest" "$state/done" || fail 'current native archive has no receipt in done'
        grep -qxF "t/dep@native dep-1.0 $digest" "$state/packaged" || fail 'current native archive has no receipt in packaged'
    else
        ! grep -q '^t/dep@native ' "$state/done" || fail "$case_name: a receipt was written without a matching archive"
        ! grep -q '^t/dep@native ' "$state/packaged" || fail "$case_name: a packaged row was written without a matching archive"
    fi
done
echo 'PASS: both commands separate native and target archives. Only selected-build installs the leaves.'
