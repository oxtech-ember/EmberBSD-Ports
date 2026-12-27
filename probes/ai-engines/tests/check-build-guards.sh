#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu
[ "$#" = 1 ] || exit 2
build=$1
recipe=$(CDPATH= cd "$(dirname "$build")" && pwd)
tmp=$(mktemp -d "${TMPDIR:-/tmp}/ember-ai-guards.XXXXXX")
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
mkdir "$tmp/existing" "$tmp/cache"
printf 'preserve\n' > "$tmp/existing/sentinel"
if sh "$build" "$tmp/existing" "$tmp/cache" > "$tmp/existing.log" 2>&1; then
    echo 'Existing work tree accepted.' >&2; exit 1
fi
[ "$(cat "$tmp/existing/sentinel")" = preserve ]
while read -r name hash url; do
    printf 'corrupt\n' > "$tmp/cache/$name"
done < "$recipe/../onnxruntime/model-sources.tsv"
if sh "$build" "$tmp/bad-source" "$tmp/cache" > "$tmp/source.log" 2>&1; then
    echo 'Corrupt source archive accepted.' >&2; exit 1
fi
grep -q 'Checksum mismatch' "$tmp/source.log"
[ ! -d "$tmp/bad-source/fixtures" ]
printf 'PASS build guards: existing tree and corrupt input before extraction\n'
