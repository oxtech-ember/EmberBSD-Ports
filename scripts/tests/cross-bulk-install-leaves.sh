#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Check the SDK install through the stage supervisor.
set -eu
[ "$#" -eq 1 ] || { echo 'Usage: cross-bulk-install-leaves.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
shell=${CROSS_BULK_TEST_SHELL:-$(command -v sh)}
CROSS_BULK_TEST_SETUP_ONLY=yes "$shell" "$ports/scripts/tests/cross-bulk-selected-build.sh" "$out"
export BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree"
export CROSS_BULK_SHELL="$shell" CROSS_BULK_RELEASE_URL="" CROSS_BULK_INSTALL_LEAVES=yes
"$shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" > "$out/install.log" 2>&1
for pkg in dep app; do
    [ -s "$out/target-db/$pkg-1.0/+CONTENTS" ] || { echo "Missing installed $pkg" >&2; exit 1; }
done
[ "$(grep -c '^TARGET package-install$' "$out/targets")" = 2 ]
echo "PASS: SDK installation includes both a dependency and its selected target leaf"
