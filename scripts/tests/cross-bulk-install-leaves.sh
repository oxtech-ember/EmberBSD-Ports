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
export CROSS_BULK_SHELL="$shell" CROSS_BULK_RELEASE_URL=""
"$shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" > "$out/install.log" 2>&1
for pkg in dep app; do
    [ -s "$out/target-db/$pkg-1.0/+CONTENTS" ] || { echo "Missing installed $pkg" >&2; exit 1; }
done
[ "$(grep -c '^TARGET package-install$' "$out/targets")" = 2 ]
[ -s "$out/packages/reuse-providers/app-1.0" ]
# A saved schedule can install an archive even if it has no order inputs.
rm "$out/target-db/app-1.0/+CONTENTS"
cp "$out/state/order" "$out/previous-order"
: > "$out/targets"
"$shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/state/order" "$out/state" > "$out/saved.log" 2>&1
cmp "$out/state/order" "$out/previous-order"
[ -s "$out/target-db/app-1.0/+CONTENTS" ]
! grep -Eq '^TARGET (package|package-install)$' "$out/targets" || exit 1
# Only a matching producer record can explain a change of host tools.
sed -n '/^previous_build()$/,/^}/p; /^changed_host_tools()$/,/^}/p; /^explain_source_build()$/,/^}/p' \
    "$ports/scripts/cross-bulk.sh" > "$out/explain.sh"
(
    . "$out/explain.sh"
    name=app-1.0 path=cat/app key=cat_app state=$out/other-state log=$out/miss.log
    reuse_store=$out/packages/reuse-keys sac_check=$out/current
    mkdir "$state"
    history=$out/packages/reuse-providers/$name
    read -r producer digest inputs_digest providers < "$history"
    printf '%s\n' 'tool demo-tool-1.0' 'bootstrap config-2.0' >> "$history"
    printf '%s\n' 'tool demo-tool>=1 demo-tool-1.0nb1' 'bootstrap config>=2 config-2.0' \
        'full lib>=2 lib-2.0' > "$sac_check.rdepends"
    reuse_reason=key-miss s3_reason=key-not-in-catalog sac_deps=changed
    explain_source_build
    grep -qx 'cat/app provider-interface key-not-in-catalog tool=demo-tool-1.0->demo-tool-1.0nb1' \
        "$state/reuse-misses"
    printf '%s\n' 'different archive' > "$out/packages/reuse-by-name/$name"
    reuse_reason=key-miss
    explain_source_build
    grep -qx 'cat/app key-miss key-not-in-catalog' "$state/reuse-misses"
)
echo "PASS: selected builds install a dependency and its leaf, including a saved archive"
