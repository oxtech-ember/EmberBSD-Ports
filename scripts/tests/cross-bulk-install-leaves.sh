#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Check the SDK install through the stage supervisor.
set -eu
[ "$#" -eq 1 ] || { echo 'Usage: cross-bulk-install-leaves.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
shell=${CROSS_BULK_TEST_SHELL:-$(command -v sh)}
CROSS_BULK_TEST_SETUP_ONLY=yes CROSS_BULK_TEST_HOST_PYTHON="$out/tools/bin/python" \
    "$shell" "$ports/scripts/tests/cross-bulk-selected-build.sh" "$out"
mkdir -p "$out/tools/bin"
ln -s "$CROSS_BULK_TEST_HOST_PYTHON" "$out/tools/bin/python"
cat > "$out/tools/bin/ccache" <<WRAP
#!/bin/sh
[ "\$1" = --print-stats ] || exit 1
echo stats >> "$out/stats"
if [ -s "$out/archive-generations" ]; then echo 'direct_cache_hit 2'; else echo 'direct_cache_hit 0'; fi
WRAP
chmod +x "$out/tools/bin/ccache"
export BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree"
export CROSS_BULK_SHELL="$shell" CROSS_BULK_RELEASE_URL=""
"$shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" > "$out/install.log" 2>&1
for pkg in dep app; do
    [ -s "$out/target-db/$pkg-1.0/+CONTENTS" ] || { echo "Missing installed $pkg" >&2; exit 1; }
done
[ "$(grep -c '^TARGET package-install$' "$out/targets")" = 2 ]
[ -s "$out/packages/reuse-providers/app-1.0" ]
[ "$(wc -l < "$out/stats")" -eq 2 ]
grep -Fxq 'ccache (shared): hits=2 misses=0' "$out/install.log"
grep -Fxq 'Packages: installed=0 local=0 signed=0 built=2' "$out/install.log"
: > "$out/stats"
# An archive hit in the same or a new state must keep the verified
# provider records. Each new record is published by atomic replacement.
provider_cache=$out/packages/provider-interfaces
ls -di "$provider_cache"/* > "$out/provider-cache.before"
cp "$out/state/order" "$out/previous-order"
mkdir "$out/state-again"
cp "$out/state/order" "$out/state/edges" "$out/state/target-build-edges" "$out/state/roots" "$out/state-again/"
for saved in "$out/state" "$out/state-again"; do
    rm "$out/target-db/app-1.0/+CONTENTS"
    : > "$out/targets"
    "$shell" "$ports/scripts/cross-bulk.sh" selected-build "$saved/order" "$saved" > "$saved/saved.log" 2>&1
    cmp "$saved/order" "$out/previous-order"
    [ -s "$out/target-db/app-1.0/+CONTENTS" ]
    [ ! -s "$out/stats" ] || { echo 'archive reuse queried ccache' >&2; exit 1; }
    grep -Fxq 'Packages: installed=0 local=2 signed=0 built=0' "$saved/saved.log"
    ! grep -Eq '^TARGET (package|package-install)$' "$out/targets" || exit 1
    ls -di "$provider_cache"/* > "$out/provider-cache.after"
    cmp "$out/provider-cache.before" "$out/provider-cache.after" || {
        echo 'Saved archive reuse replaced the provider cache' >&2
        exit 1
    }
done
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
