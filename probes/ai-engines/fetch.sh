#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu
[ "$#" = 1 ] || { echo 'Usage: fetch.sh ARCHIVE_DIRECTORY' >&2; exit 2; }
recipe=$(CDPATH= cd "$(dirname "$0")" && pwd)
mkdir -p "$1"
cache=$(CDPATH= cd "$1" && pwd)
. "$recipe/asset-digest.sh"
# An existing archive must verify; it is never silently replaced.
while read -r name expected url; do
    [ -n "$name" ] || continue
    if [ -f "$cache/$name" ]; then
        [ "$(asset_sha256 "$cache/$name")" = "$expected" ] || { echo "Checksum mismatch: $name" >&2; exit 1; }
    else
        part=$(mktemp "$cache/$name.XXXXXXXX")
        trap 'rm -f "$part"' EXIT HUP INT TERM
        curl -fLsS --retry 2 --connect-timeout 20 --max-time 1200 "$url" -o "$part"
        [ "$(asset_sha256 "$part")" = "$expected" ] || { echo "Checksum mismatch: $name" >&2; exit 1; }
        mv "$part" "$cache/$name"
        trap - EXIT HUP INT TERM
    fi
    printf 'Verified %s\n' "$name"
done < "$recipe/../onnxruntime/model-sources.tsv"
