#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). A serial order reads each dependency's
# build options once per role and produces the same graph as an uncached run.
# Fetch reuses the cache only while the inputs of the order run are unchanged.
# BMAKE, MAKECONF and PKGSRCDIR select a prepared cross tree as for
# scripts/cross-bulk.sh. Select roots that share an uninstalled dependency
# with build options.
set -eu
[ "$#" -ge 2 ] || { echo 'Usage: cross-bulk-options-cache.sh NEW_OUTPUT PKGPATH...' >&2; exit 2; }
out=$1
shift
: "${BMAKE:?}" "${MAKECONF:?}" "${PKGSRCDIR:?}"
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
mkdir "$out" "$out/distfiles"
printf '%s\n' "$@" > "$out/list"
printf '.include "%s"\n' "$MAKECONF" > "$out/mk.conf"
# The nested build options query runs ${MAKE}; count it per role and directory.
# A "nocache" file drops the cache from the command line, as before.
# A fetch only parses the package; nothing is downloaded.
cat > "$out/make" <<WRAP
#!/bin/sh
case " \$* " in *" VARNAME=PKG_OPTIONS "*)
    printf '%s %s\n' "\${test_cache_role:-uncached}" "\$(pwd -P)" >> "\$(cat $out/current)" ;;
esac
exec "$BMAKE" "\$@"
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
for arg do
    shift
    case "\$arg" in
        PBULK_CACHE_DIRECTORY=*) export test_cache_role=\${arg##*/}
            [ -e $out/nocache ] && continue
            echo "\$arg" >> $out/cache-args ;;
        fetch) echo fetch >> $out/fetch-calls
            set -- "\$@" show-var VARNAME=PKGNAME; continue ;;
    esac
    set -- "\$@" "\$arg"
done
exec "$BMAKE" MAKE=$out/make DISTDIR=$out/distfiles "\$@"
WRAP
chmod +x "$out/make" "$out/bmake"
run()
{
    echo "$out/$1.queries" > "$out/current"
    : > "$out/fetch-calls"
    # Parallel consumers can both query an empty cache before either writes it.
    MAKECONF=$out/mk.conf BMAKE=$ports/scripts/tests/cross-bulk-bmake-proxy.sh \
        CROSS_BULK_TEST_REAL_BMAKE=$out/bmake CROSS_BULK_JOBS=1 \
        sh "$ports/scripts/cross-bulk.sh" "$2" "$out/list" "$out/$3" > "$out/$1.log" 2>&1 || {
        cat "$out/$1.log" >&2
        echo "FAIL: $1" >&2
        exit 1
    }
    if [ "$2" = fetch ]; then
        [ -s "$out/fetch-calls" ] && [ ! -s "$out/$3/failed-fetch" ] || {
            echo "FAIL: $1 did not complete the simulated fetch" >&2; exit 1; }
    fi
    touch "$out/$1.queries"
}
touch "$out/nocache"
run plain order plain
rm "$out/nocache"
run cached order cached
for name in order edges skipped; do
    cmp -s "$out/plain/$name" "$out/cached/$name" || { echo "FAIL: $name differs with the cache" >&2; exit 1; }
done
plain=$(($(wc -l < "$out/plain.queries")))
cached=$(($(wc -l < "$out/cached.queries")))
dirs=$(($(sort -u "$out/cached.queries" | wc -l)))
[ "$plain" -gt "$cached" ] || { echo "FAIL: $plain queries without and $cached with the cache" >&2; exit 1; }
[ "$cached" -eq "$dirs" ] || { echo "FAIL: $cached queries for $dirs packages with the cache" >&2; exit 1; }
# Fetch in the same run reuses the cache and asks for nothing more.
: > "$out/cache-args"
run fetch fetch cached
[ -s "$out/cache-args" ] || { echo 'FAIL: fetch did not reuse the order cache' >&2; exit 1; }
[ ! -s "$out/fetch.queries" ] || { echo 'FAIL: fetch queried build options again' >&2; exit 1; }
# A MAKECONF changed after order makes fetch query without the cache.
echo '# changed' >> "$out/mk.conf"
: > "$out/cache-args"
run changed fetch cached
[ ! -s "$out/cache-args" ] || { echo 'FAIL: fetch reused the cache of an older MAKECONF' >&2; exit 1; }
grep -q 'not from this tree' "$out/changed.log" || { echo 'FAIL: no note about the unused cache' >&2; exit 1; }
echo "PASS: $plain option queries without the cache, $cached with it, same order; fetch reuses it only unchanged"
