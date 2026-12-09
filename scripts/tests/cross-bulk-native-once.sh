#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). The bulk helper verifies the native prefix once.
# BMAKE, MAKECONF and PKGSRCDIR select a prepared cross tree as for
# scripts/cross-bulk.sh. PKGPATH is a package with target dependencies.
set -eu
[ "$#" = 3 ] || { echo 'Usage: cross-bulk-native-once.sh HOST_PREFIX PKGPATH NEW_OUTPUT' >&2; exit 2; }
prefix=$1 path=$2 out=$3
: "${BMAKE:?}" "${MAKECONF:?}" "${PKGSRCDIR:?}"
case "$prefix$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
mkdir "$out"
# Count native selection operations without counting other SDK Python helpers.
cat > "$out/python" <<WRAP
#!/bin/sh
case " \$* " in
    *"/prepare-native-tools.py "*" refresh "*)
        echo refresh >> $out/refresh-calls
        [ ! -e $out/fail-refresh ] || exit 1 ;;
    *"/prepare-native-tools.py "*" verify "*)
        echo verify >> $out/verify-calls ;;
esac
exec $prefix/bin/python3.15 "\$@"
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
exec "$BMAKE" EMBERBSD_HOST_PYTHON=$out/python "\$@"
WRAP
chmod +x "$out/python" "$out/bmake"
echo "$path" > "$out/list"
: > "$out/refresh-calls"
: > "$out/verify-calls"
BMAKE=$ports/scripts/tests/cross-bulk-bmake-proxy.sh CROSS_BULK_TEST_REAL_BMAKE=$out/bmake \
    sh "$ports/scripts/cross-bulk.sh" order "$out/list" "$out/state" > "$out/order.log"
packages=$(($(wc -l < "$out/state/order")))
refreshes=$(($(wc -l < "$out/refresh-calls")))
verifies=$(($(wc -l < "$out/verify-calls")))
[ "$packages" -gt 1 ] || { echo "FAIL: $path has no target dependencies" >&2; exit 1; }
# A keyed export can verify the bootstrap Python selection before locking it.
[ "$refreshes" -eq 1 ] && [ "$verifies" -le 1 ] || {
    echo "FAIL: $refreshes refreshes and $verifies bootstrap verifies for $packages packages" >&2
    exit 1
}
# A failed refresh stops the run before any package query. Keep the bootstrap
# verifier and the shared stage lock helper working.
: > "$out/fail-refresh"
if BMAKE=$ports/scripts/tests/cross-bulk-bmake-proxy.sh CROSS_BULK_TEST_REAL_BMAKE=$out/bmake \
    sh "$ports/scripts/cross-bulk.sh" order "$out/list" "$out/bad" 2> "$out/bad.err"; then
    echo 'FAIL: an unverified prefix was accepted' >&2; exit 1
fi
grep -q 'failed verification' "$out/bad.err" || { echo 'FAIL: missing verification error' >&2; exit 1; }
[ ! -e "$out/bad/order" ] || { echo 'FAIL: order written without verification' >&2; exit 1; }
echo "PASS: one refresh and $verifies bootstrap verifies for $packages packages; a failed refresh stops the run"
