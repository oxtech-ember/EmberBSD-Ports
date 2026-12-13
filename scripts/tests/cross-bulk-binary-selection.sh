#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Source planning exposes exact package identities without another metadata walk.
set -eu
out=$1
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
selected_shell=${CROSS_BULK_TEST_SHELL:-$(command -v sh)}
selected_python=${CROSS_BULK_TEST_HOST_PYTHON:?Select the SDK host Python}
CROSS_BULK_TEST_SETUP_ONLY=yes \
    sh "$ports/scripts/tests/cross-bulk-selected-build.sh" "$out" > "$out.log" 2>&1
printf '%s\n' cat/app > "$out/roots"
BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    sh "$ports/scripts/cross-bulk.sh" selected-order "$out/roots" "$out/state" > "$out/order-binary.log" 2>&1
grep -qx 'cat/app app-1.0' "$out/state/packages"
grep -qx 'cat/dep dep-1.0' "$out/state/packages"

# Emulate the supervised build entry with exact, stage-locked work paths.
cat > "$out/supervised-build" <<WRAP
#!/bin/sh
state=\$1
selection=\$2
list=\${3:-\$state/order}
manifest=\$state/stage-manifest
locks=\$state/stage-locks.json
printf '%s\\n' '$out/work/cat/app' '$out/work/cat/probe' '$out/work/cat/tool' '$out/work/cat/toold' > "\$manifest"
if [ ! -f '$out/drop-dep-lock' ]; then
    printf '%s\\n' '$out/work/cat/dep' >> "\$manifest"
fi
printf '[{"root":"$out/work/cat","work":"$out/work/cat/app","node":"cat/app"},{"root":"$out/work/cat","work":"$out/work/cat/dep","node":"cat/dep"},{"root":"$out/work/cat","work":"$out/work/cat/probe","node":"cat/probe"},{"root":"$out/work/cat","work":"$out/work/cat/tool","node":"cat/tool@native"},{"root":"$out/work/cat","work":"$out/work/cat/toold","node":"cat/toold@native"}]\\n' > "\$locks"
CROSS_BULK_SUPERVISED="\$\$|build|\$list|\$state" \\
CROSS_BULK_STAGE_MANIFEST="\$manifest" CROSS_BULK_STAGE_LOCKS="\$locks" \\
CROSS_BULK_BINARY_INSTALLED="\$selection" \\
    '$selected_shell' '$ports/scripts/cross-bulk.sh' build "\$list" "\$state"
WRAP
chmod +x "$out/supervised-build"
prepare_and_project()
{
    state=$1
    suffix=$2
    candidates=$out/$suffix-candidates
    "$out/pkg_info" -K "$out/target-db" -e '*' > "$out/$suffix-installed"
    "$selected_python" -B -E -S "$ports/scripts/cross-bulk-binary-graph.py" prepare \
        --selection "$out/binary-installed" --packages "$state/packages" \
        --installed "$out/$suffix-installed" --locks "$state/stage-locks.json" \
        --output "$candidates" > "$out/$suffix-prepare.log"
    "$selected_python" -B -E -S "$ports/scripts/cross-bulk-binary-graph.py" project \
        --roots "$state/roots" --order "$state/order" --edges "$state/edges" \
        --target-build-edges "$state/target-build-edges" \
        --candidates "$candidates" --manifest "$state/stage-manifest" \
        --output-order "$out/$suffix-order-projected" \
        --output-edges "$out/$suffix-edges-projected" --projected "$out/$suffix-binaries-projected" \
        > "$out/$suffix-project.log"
}
# A signed-binary selection only permits exact names that remain installed.
for pkg in app dep; do
    mkdir -p "$out/target-db/$pkg-1.0"
    printf '@name %s-1.0\n' "$pkg" > "$out/target-db/$pkg-1.0/+CONTENTS"
done
cat > "$out/pkg_info" <<'WRAPPER'
#!/bin/sh
out=${0%/*}
db=
while [ "$#" -gt 0 ]; do
    case "$1" in
        -K) db=$2; shift 2 ;;
        -e) pattern=$2; break ;;
        *) shift ;;
    esac
done
if [ "$pattern" = '*' ]; then
    for contents in "$db"/*/+CONTENTS; do
        [ -f "$contents" ] || continue
        sed -n 's/^@name //p' "$contents"
    done
    [ ! -f "$out/race-app-after-inventory" ] || : > "$out/race-app-dropped"
    exit 0
fi
[ "$pattern" != app-1.0 ] || [ ! -f "$out/race-app-dropped" ] || exit 1
[ -n "$db" ] && [ -f "$db/$pattern/+CONTENTS" ] || exit 1
echo "$pattern"
exit 0
WRAPPER
cp "$out/state/packages" "$out/binary-installed"
rm -f "$out/state/done" "$out/packages/All/app-1.0.tgz" "$out/packages/All/dep-1.0.tgz"
: > "$out/targets"
BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_BINARY_INSTALLED="$out/binary-installed" \
    sh "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" > "$out/build-binary.log" 2>&1
[ ! -s "$out/targets" ] || { echo 'Installed binaries were rebuilt' >&2; exit 1; }
# A new SDK selection file must use the same package metadata as its predecessor.
mv "$out/bmake" "$out/bmake-fixture"
cat > "$out/bmake" <<'WRAPPER'
#!/bin/sh
if [ "${CROSS_BULK_BINARY_INSTALLED+x}" = x ]; then
    echo 'The SDK selection reached bmake' >&2
    exit 1
fi
exec "${0%/*}/bmake-fixture" "$@"
WRAPPER
chmod +x "$out/bmake"
build_with_selection()
{
    BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
        CROSS_BULK_BINARY_INSTALLED="$1" \
        sh "$ports/scripts/cross-bulk.sh" build "$out/state/order" "$out/state"
}
cp "$out/binary-installed" "$out/next-selection"
build_with_selection "$out/binary-installed" > "$out/first-manifest.log" 2>&1
: > "$out/calls"
build_with_selection "$out/next-selection" > "$out/next-manifest.log" 2>&1
if grep -E '/cat/(app|dep) show-vars$' "$out/calls" >&2; then
    echo 'Changing the SDK selection file repeated the package metadata queries' >&2
    exit 1
fi
[ ! -s "$out/targets" ] || { echo 'Installed binaries were rebuilt' >&2; exit 1; }

# An exact installed binary may drop its build-only native tools from the
# build graph. Keep target runtime edges and preserve the source-build control.
mkdir -p "$out/tree/cat/tool" "$out/tree/cat/toold"
: > "$out/tree/cat/tool/Makefile"
: > "$out/tree/cat/toold/Makefile"
: > "$out/add-tool-dep"
mkdir -p "$out/tree/cat/probe"
: > "$out/tree/cat/probe/Makefile"
: > "$out/add-target-build-dep"
: > "$out/add-native-parent"
printf '%s\n' cat/app > "$out/prune-roots"
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/prune-roots" "$out/prune-state" \
    > "$out/prune-order.log" 2>&1 || {
        echo "binary dependency fixture order failed: $(cat "$out/prune-order.log")" >&2
        exit 1
    }
printf 'cat/app app-1.0\ncat/dep dep-1.0\n' > "$out/binary-installed"
: > "$out/break-tool"
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$out/supervised-build" "$out/prune-state" "$out/binary-installed" \
    > "$out/prune-build.log" 2>&1 || {
        echo "binary dependency fixture build failed: $(cat "$out/prune-build.log")" >&2
        exit 1
    }
prepare_and_project "$out/prune-state" prune
if grep -qx 'cat/probe' "$out/prune-order-projected"; then
    echo 'A verified binary retained its target build-only probe' >&2
    exit 1
fi
grep -qx 'cat/dep cat/app' "$out/prune-edges-projected" || {
    echo 'Binary projection dropped the target runtime edge' >&2
    exit 1
}
if grep -q '^cat/tool@native$' "$out/prune-order-projected"; then
    echo 'Binary projection retained an unshared native build-only tool' >&2
    exit 1
fi
if grep -q '^cat/toold@native$' "$out/prune-order-projected"; then
    echo 'Binary projection retained an orphaned native tool prerequisite' >&2
    exit 1
fi
printf '%s\n' 'cat/tool@native' > "$out/native-roots"
"$selected_python" -B -E -S "$ports/scripts/cross-bulk-binary-graph.py" project \
    --roots "$out/native-roots" --order "$out/prune-state/order" --edges "$out/prune-state/edges" \
    --candidates "$out/prune-candidates" --manifest "$out/prune-state/stage-manifest" \
    --output-order "$out/native-root-order" \
    --output-edges "$out/native-root-edges" --projected "$out/native-root-binaries" \
    > "$out/native-root-project.log"
grep -qx 'cat/tool@native' "$out/native-root-order" || {
    echo 'Projection removed an explicitly requested native root' >&2
    exit 1
}
grep -qx 'cat/toold@native' "$out/native-root-order" || {
    echo 'Projection removed a native root prerequisite' >&2
    exit 1
}
grep -qx 'cat/app' "$out/prune-state/roots" || {
    echo 'Binary projection lost the explicit target root' >&2
    exit 1
}
if grep -q '^cat/tool@native ' "$out/prune-state/failed"; then
    echo 'Selected binary tried to build its broken native tool' >&2
    exit 1
fi

# A stage lock must cover each binary whose native tool edge is removed.
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/prune-roots" "$out/unlocked-state" \
    > "$out/unlocked-order.log" 2>&1 || {
        echo "unlocked-stage order failed: $(cat "$out/unlocked-order.log")" >&2
        exit 1
    }
: > "$out/drop-dep-lock"
rc=0
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$out/supervised-build" "$out/unlocked-state" "$out/binary-installed" \
    > "$out/unlocked-build.log" 2>&1 || rc=$?
rm -f "$out/drop-dep-lock"
[ "$rc" -eq 1 ] || {
    echo "Unlocked-stage control returned $rc, expected retained-tool failure" >&2
    exit 1
}
grep -q 'Binary graph projection: 1 installed targets; cut 1 native edges' \
    "$out/unlocked-state/logs/binary-projection.log" || {
        echo 'Projection cut an edge for a target without a verified stage lock' >&2
        exit 1
    }
grep -q '^cat/tool@native ' "$out/unlocked-state/failed" || {
    echo 'An unlocked target did not retain its native build tool' >&2
    exit 1
}

# A native tool shared by a source consumer remains in the projected graph.
mkdir -p "$out/tree/cat/source"
: > "$out/tree/cat/source/Makefile"
printf '%s\n' cat/app cat/source > "$out/shared-roots"
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/shared-roots" "$out/shared-state" \
    > "$out/shared-order.log" 2>&1 || {
        echo "shared source/binary order failed: $(cat "$out/shared-order.log")" >&2
        exit 1
    }
rc=0
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$out/supervised-build" "$out/shared-state" "$out/binary-installed" \
    > "$out/shared-build.log" 2>&1 || rc=$?
[ "$rc" -eq 1 ] || {
    echo "Shared source control returned $rc, expected tool build failure" >&2
    exit 1
}
prepare_and_project "$out/shared-state" shared
grep -qx 'cat/probe cat/source' "$out/shared-edges-projected" || {
    echo 'Source consumer lost its target build-only probe' >&2
    exit 1
}
if grep -qx 'cat/probe cat/app' "$out/shared-edges-projected"; then
    echo 'The source consumer kept a build-only edge on the installed binary' >&2
    exit 1
fi
grep -qx 'cat/tool@native cat/source' "$out/shared-edges-projected" || {
    echo 'Projection removed a native tool shared with a source consumer' >&2
    exit 1
}
if grep -qx 'cat/tool@native cat/app' "$out/shared-edges-projected"; then
    echo 'Projection retained the binary consumer edge for a shared native tool' >&2
    exit 1
fi
grep -qx 'cat/toold@native cat/tool@native' "$out/shared-edges-projected" || {
    echo 'Projection removed the transitive prerequisite of a shared native tool' >&2
    exit 1
}
if grep -q '^cat/app ' "$out/shared-state/failed" || grep -q '^cat/app$' "$out/shared-state/blocked"; then
    echo 'Selected binary did not finish independently of its failed shared tool' >&2
    exit 1
fi
grep -q '^cat/source ' "$out/shared-state/blocked" || {
    echo 'Source consumer did not remain blocked by its failed tool' >&2
    exit 1
}

# Without the exact signed installed provider, the same native tool remains
# required and its real package failure blocks the source consumer.
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/prune-roots" "$out/source-state" \
    > "$out/source-order.log" 2>&1 || {
        echo "source dependency fixture order failed: $(cat "$out/source-order.log")" >&2
        exit 1
    }
rc=0
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" build "$out/source-state/order" "$out/source-state" \
    > "$out/source-build.log" 2>&1 || rc=$?
[ "$rc" -eq 1 ] || {
    echo "Source control returned $rc, expected tool build failure" >&2
    exit 1
}
grep -q '^cat/tool@native ' "$out/source-state/failed" || {
    echo 'Source control did not build the required native tool' >&2
    exit 1
}
grep -q '^cat/app ' "$out/source-state/blocked" || {
    echo 'Source control did not block the consumer after its required tool failed' >&2
    exit 1
}

# If the selected app is absent from the current target pkgdb, keep the
# original source graph even when the selection file still names it.
mv "$out/target-db/app-1.0" "$out/app-db-saved"
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/prune-roots" "$out/missing-state" \
    > "$out/missing-order.log" 2>&1 || {
        echo "missing-provider order failed: $(cat "$out/missing-order.log")" >&2
        exit 1
    }
rc=0
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$out/supervised-build" "$out/missing-state" "$out/binary-installed" \
    > "$out/missing-build.log" 2>&1 || rc=$?
[ "$rc" -eq 1 ] || {
    echo "Missing-provider control returned $rc, expected source tool failure" >&2
    exit 1
}
prepare_and_project "$out/missing-state" missing
if grep -q '^cat/app[[:space:]]' "$out/missing-candidates"; then
    echo 'Missing target package was accepted as a binary projection candidate' >&2
    exit 1
fi
grep -qx 'cat/tool@native cat/app' "$out/missing-edges-projected" || {
    echo 'Missing provider incorrectly removed the source build edge' >&2
    exit 1
}
grep -q '^cat/tool@native ' "$out/missing-state/failed" || {
    echo 'Missing provider incorrectly removed its native build tool' >&2
    exit 1
}
grep -q '^cat/app ' "$out/missing-state/blocked" || {
    echo 'Missing provider did not retain the source consumer dependency' >&2
    exit 1
}
mv "$out/app-db-saved" "$out/target-db/app-1.0"

# The provider can disappear after the projection snapshot. Fail the selected
# node without compiling it against the graph whose native edge was removed.
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/prune-roots" "$out/race-state" \
    > "$out/race-order.log" 2>&1 || {
        echo "disappearing-provider order failed: $(cat "$out/race-order.log")" >&2
        exit 1
    }
: > "$out/race-app-after-inventory"
: > "$out/targets"
rc=0
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$out/supervised-build" "$out/race-state" "$out/binary-installed" \
    > "$out/race-build.log" 2>&1 || rc=$?
[ "$rc" -eq 1 ] || {
    echo "Disappearing provider returned $rc, expected fail-closed status" >&2
    exit 1
}
grep -q '^cat/app selected-binary-disappeared$' "$out/race-state/failed" || {
    echo 'Disappearing selected binary fell back to source build' >&2
    exit 1
}
[ ! -s "$out/targets" ] || {
    echo 'Disappearing selected binary started a source package target' >&2
    exit 1
}
# An SDK wave schedules only ready nodes and retains the full dependency graph.
# An earlier native binary can be in the selection but is never a target candidate.
wave=$out/native-wave-state
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/prune-roots" "$wave" \
    > "$out/native-wave-order.log" 2>&1
grep -qx 'cat/toold@native cat/tool@native' "$wave/edges"
printf '%s\n' cat/toold@native > "$wave/order"
rm -f "$wave/roots"
cp "$wave/order" "$out/native-wave-roots"
printf '%s\n' 'cat/tool@native tool-1.0' > "$out/native-wave-selection"
env BMAKE="$out/bmake-fixture" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$out/supervised-build" "$wave" "$out/native-wave-selection" "$out/native-wave-roots" \
    > "$out/native-wave-build.log" 2>&1 || {
        cat "$out/native-wave-build.log" >&2
        exit 1
    }
grep -qx 'Binary graph candidates: 0 exact installed package identities' "$wave/logs/binary-projection.log"
grep -qx 'cat/toold@native toold-1.0 native' "$wave/done"
printf '%s\n' 'PASS: source graph identities and installed binary reuse'
