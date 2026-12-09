#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). A serial order reads the build options of a
# shared dependency once per role when it uses the options cache, and more
# often without it, and both runs produce the same graph. Fetch reuses the
# cache only while the inputs of the order run are unchanged.
# A recording bmake on a small tree stands in for pkgsrc: r/one and r/two are
# the roots, both need d/shared, and shared is not installed. When a consumer
# is parsed, pkgsrc's pkg-build-options.mk asks ${MAKE} show-var
# VARNAME=PKG_OPTIONS in the directory of the uninstalled dependency, unless
# PBULK_CACHE_DIRECTORY/build-options.BASE exists; then it writes that file.
# The recording bmake does the same and counts the ${MAKE} calls.
# Usage: cross-bulk-options-cache.sh NEW_OUTPUT
set -eu
[ "$#" = 1 ] || { echo 'Usage: cross-bulk-options-cache.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
for p in r/one r/two d/shared pkgtools/pkg_install mk; do mkdir -p "$out/tree/$p"; done
mkdir -p "$out/distfiles"
mkdir -p "$out/target-db" "$out/native-db"
for p in r/one r/two d/shared pkgtools/pkg_install; do : > "$out/tree/$p/Makefile"; done
: > "$out/mk.conf"
printf '%s\n' r/one r/two > "$out/list"
# ${MAKE} of pkg-build-options.mk: count the option queries per role and directory.
cat > "$out/make" <<WRAP
#!/bin/sh
case " \$* " in *" VARNAME=PKG_OPTIONS "*)
    printf '%s %s\n' "\${test_cache_role:-uncached}" "\$(pwd -P)" >> "\$(cat $out/current)" ;;
esac
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
dir= target= varnames= cache=
for arg do
    case "\$arg" in
        -C) next=dir ;;
        PBULK_CACHE_DIRECTORY=*) cache=\${arg#PBULK_CACHE_DIRECTORY=}
            export test_cache_role=\${cache##*/}
            [ -e \$out/nocache ] && cache=
            echo "\$arg" >> \$out/cache-args ;;
        VARNAME=*|VARNAMES=*) varnames=\${arg#*=} ;;
        show-var|show-vars|fetch) target=\$arg ;;
    esac
    [ "\${next:-}" = dir ] && [ "\$arg" != -C ] && { dir=\$arg; next=; }
done
pkg=\${dir%/}; pkg=\${pkg##*/}
# The consumer parses the buildlink of its uninstalled dependency, which
# reads the dependency's build options (pkg-build-options.mk).
options() {
    case "\$pkg" in one|two) ;; *) return 0 ;; esac
    [ -n "\$cache" ] && [ -f "\$cache/build-options.shared" ] && return 0
    ( cd \$out/tree/d/shared && \$out/make show-var VARNAME=PKG_OPTIONS ) || return 1
    [ -z "\$cache" ] || { mkdir -p "\$cache"; echo 'PKG_BUILD_OPTIONS.shared=' > "\$cache/build-options.shared"; }
}
value() {
    case "\$1" in
        PKGNAME) echo "\$pkg-1.0" ;;
        PKGBASE) echo "\$pkg" ;;
        DEPENDS) case "\$pkg" in one|two) echo 'shared>=1.0:../../d/shared' ;; *) echo ;; esac ;;
        _PKG_DBDIR) echo \$out/target-db ;;
        _HOST_PKG_DBDIR) echo \$out/native-db ;;
        EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
        PKG_INFO) echo "\$out/pkg_info -K \$out/native-db" ;;
        DISTDIR) echo \$out/distfiles ;;
        CROSSTARGETSETTINGS) echo 'TARGET_OPSYS=NetBSD TARGET_MACHINE_ARCH=aarch64' ;;
        .MAKE.MAKEFILES) echo "\$dir/Makefile \$out/mk.conf" ;;
        .CURDIR) echo "\$dir/Makefile" ;;
        *) echo ;;
    esac
}
case "\$target" in
    show-var|show-vars)
        case " \$varnames " in *" DEPENDS "*|*" PKG_SKIP_REASON "*) options || exit 1 ;; esac
        for n in \$varnames; do value "\$n"; done ;;
    fetch) options || exit 1
        echo "\${dir#"\$out/tree/"}" >> \$out/fetch-calls ;;
    *) echo "unexpected bmake target: \$target" >&2; exit 2 ;;
esac
WRAP
printf '#!/bin/sh\nexit 1\n' > "$out/pkg_info"
chmod +x "$out/make" "$out/bmake" "$out/pkg_info"
fail() { echo "FAIL: $*" >&2; exit 1; }
run()
{
    echo "$out/$1.queries" > "$out/current"
    : > "$out/fetch-calls"
    MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree BMAKE=$ports/scripts/tests/lib/bmake-proxy.sh \
        CROSS_BULK_TEST_REAL_BMAKE=$out/bmake CROSS_BULK_JOBS=1 CROSS_BULK_VARS_CACHE=no \
        sh "$ports/scripts/cross-bulk.sh" "$2" "$out/list" "$out/$3" > "$out/$1.log" 2>&1 || {
        cat "$out/$1.log" >&2
        fail "$1"
    }
    if [ "$2" = fetch ]; then
        [ ! -s "$out/$3/failed-fetch" ] || fail "$1 recorded a failed fetch"
        sort "$out/fetch-calls" > "$out/fetched"
        cmp -s "$out/expected-fetch" "$out/fetched" || fail "$1 did not fetch the three fixture packages"
    fi
    touch "$out/$1.queries"
}
touch "$out/nocache"
run plain order plain
rm "$out/nocache"
run cached order cached
for name in order edges skipped; do
    cmp -s "$out/plain/$name" "$out/cached/$name" || fail "$name differs with the cache"
done
plain=$(($(wc -l < "$out/plain.queries")))
cached=$(($(wc -l < "$out/cached.queries")))
dirs=$(($(sort -u "$out/cached.queries" | wc -l)))
[ "$plain" -gt "$cached" ] || fail "$plain queries without and $cached with the cache"
[ "$cached" -eq "$dirs" ] || fail "$cached queries for $dirs packages with the cache"
# Fetch in the same run reuses the cache and asks for nothing more.
printf '%s\n' d/shared r/one r/two > "$out/expected-fetch"
: > "$out/cache-args"
run fetch fetch cached
[ -s "$out/cache-args" ] || fail 'fetch did not reuse the order cache'
[ ! -s "$out/fetch.queries" ] || fail 'fetch queried build options again'
# A MAKECONF changed after order makes fetch query without the cache.
echo '# changed' >> "$out/mk.conf"
: > "$out/cache-args"
run changed fetch cached
[ ! -s "$out/cache-args" ] || fail 'fetch reused the cache of an older MAKECONF'
shared=$(CDPATH= cd "$out/tree/d/shared" && pwd -P)
# Each consumer reads the options for the skip check and the fetch target.
printf 'uncached %s\n' "$shared" "$shared" "$shared" "$shared" > "$out/expected-queries"
cmp -s "$out/expected-queries" "$out/changed.queries" || fail 'missing uncached option queries after MAKECONF changed'
grep -q 'not from this tree' "$out/changed.log" || fail 'no note about the unused cache'
echo "PASS: $plain option queries without the cache, $cached with it, same order; fetch reuses it only unchanged"
