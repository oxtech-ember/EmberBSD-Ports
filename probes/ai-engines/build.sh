#!/bin/sh
# SPDX-License-Identifier: MIT
# Prepare verified test data. The installed packages provide all engines.
set -eu
[ "$#" -ge 1 ] && [ "$#" -le 2 ] || { echo 'Usage: build.sh NEW_WORK [ARCHIVE_DIRECTORY]' >&2; exit 2; }
work=$1
cache=${2:-$work/cache}
case "$work" in /*) ;; *) echo 'Use an absolute work path.' >&2; exit 2;; esac
case "$cache" in /*) ;; *) echo 'Use an absolute cache path.' >&2; exit 2;; esac
[ ! -e "$work" ] && [ ! -L "$work" ] || { echo 'Preserve the existing work tree.' >&2; exit 2; }
recipe=$(CDPATH= cd "$(dirname "$0")" && pwd -P)
. "$recipe/asset-digest.sh"
mkdir "$work"
mkdir "$work/logs"
sh "$recipe/fetch.sh" "$cache" > "$work/logs/assets.txt"
read -r name hash url < "$recipe/../onnxruntime/model-sources.tsv"
root=${name%.tar.gz}
mkdir "$work/fixtures"
while read -r path expected; do
    file="$work/fixtures/${path##*/}"
    "${TAR:-tar}" -xOf "$cache/$name" "$root/$path" > "$file"
    digest=$(asset_sha256 "$file")
    [ "$digest" = "$expected" ] || { echo "Checksum mismatch: $path" >&2; exit 1; }
done < "$recipe/models.tsv"
"${TAR:-tar}" -xOf "$cache/$name" "$root/LICENSE" > "$work/fixtures/LICENSE"
