#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Exercise the real fetch dispatcher without downloading a distfile.
set -eu
out=${1:?select a new absolute scratch directory}
case "$out" in /*) ;; *) exit 2 ;; esac
mkdir "$out"
mkdir -p "$out/tree/pkgtools/pkg_install" "$out/state" "$out/dist"
ports=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd -P)
export BMAKE="$out/make" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" CROSS_BULK_JOBS=2
export FETCH_TEST="$out"
touch "$MAKECONF" "$out/state/edges"
printf '%s\n' cat/a cat/b cat/c cat/d > "$out/state/order"
for pkg in a b c d; do
    mkdir -p "$out/tree/cat/$pkg"
    case "$pkg" in a|c) filename=common ;; b) filename=independent ;; d) continue ;; esac
    echo "Size ($filename) = 123 bytes" > "$out/tree/cat/$pkg/distinfo"
done
cat > "$BMAKE" <<'SH'
#!/bin/sh
set -eu
cd "$FETCH_TEST"
case " $* " in
    *VARNAME=EMBERBSD_NATIVE_TOOLSET_VERIFIED*) echo fixture ;;
    *VARNAME=DISTDIR*) echo "$FETCH_TEST/dist" ;;
    *" fetch "*)
        case " $* " in
            *"/cat/a "*) kind=common; peer=independent ;;
            *"/cat/b "*) kind=independent; peer=common ;;
            *"/cat/c "*) kind=common; peer= ;;
            *"/cat/d "*) [ ! -d common ] && [ ! -d independent ] || exit 8
                echo serial >> completed; exit 0 ;;
            *) exit 7 ;;
        esac
        mkdir "$kind" || exit 9
        touch "$kind.started"
        if [ -n "$peer" ]; then
            n=0
            while [ ! -f "$peer.started" ]; do
                n=$((n+1))
                [ "$n" -lt 100 ] || exit 10
                sleep 0.05
            done
        fi
        echo "$kind" >> completed
        rmdir "$kind" ;;
esac
SH
chmod +x "$BMAKE"
sh "$ports/scripts/cross-bulk.sh" fetch "$out/state/order" "$out/state"
[ ! -s "$out/state/failed-fetch" ]
[ "$(wc -l < "$out/completed")" -eq 4 ] && [ "$(tail -1 "$out/completed")" = serial ]
echo 'PASS: concurrent fetch with shared and unclassified distfiles'
