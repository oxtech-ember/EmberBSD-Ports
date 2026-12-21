#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
# Compare the standalone probes with the selected pkgsrc export.
set -eu
: "${BMAKE:?Select SDK bmake}" "${MAKECONF:?Select the pkgsrc profile}"
[ "$#" = 1 ] || { echo "Usage: $0 EXPORTED_PKGSRC" >&2; exit 2; }
selector=$(dirname "$0")/../tool-version.sh
for recipe in lang/llvm devel/meson devel/cppcheck; do
    actual=$(sh "$selector" "${recipe##*/}")
    expected=$("$BMAKE" -C "$1/$recipe" -V '${PKGVERSION_NOREV}')
    [ "$actual" = "$expected" ] || {
        echo "$recipe: probe $actual differs from pkgsrc $expected" >&2
        exit 1
    }
done
if sh "$selector" unknown 2>/dev/null; then
    echo 'The selector accepted an unknown tool' >&2
    exit 1
fi
