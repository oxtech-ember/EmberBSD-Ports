#!/bin/sh
# SPDX-License-Identifier: MIT
# Regenerate LiteRT schemas with the selected host flatc.
set -eu
[ "$#" = 2 ] || [ "$#" = 3 ] || { echo 'Usage: regenerate-schemas.sh FLATC LITERT_SOURCE [TENSORFLOW_SOURCE]' >&2; exit 2; }
flatc=$1
litert=$2
tensorflow=${3:-$litert/tensorflow}
scratch=$(mktemp -d "$litert/.schemas.XXXXXXXX")
trap 'rm -rf "$scratch"' EXIT HUP INT TERM

regenerate()
{
    schema=$1
    destination=$2
    [ -f "$schema" ] || { echo "Missing schema: $schema" >&2; exit 1; }
    [ -f "$destination" ] || { echo "Missing generated header: $destination" >&2; exit 1; }
    name=$(basename "$schema" .fbs)
    "$flatc" --cpp --gen-object-api --gen-compare --no-includes --gen-mutable \
        --reflect-names --cpp-ptr-type flatbuffers::unique_ptr \
        -o "$scratch" "$schema"
    sed -n '1,/^\/\/ automatically generated/{ /^\/\/ automatically generated/!p; }' \
        "$destination" > "$scratch/notice"
    cat "$scratch/notice" "$scratch/${name}_generated.h" > "$scratch/result.h"
    cmp -s "$scratch/result.h" "$destination" || cp "$scratch/result.h" "$destination"
}

for tree in \
    "$litert/tflite/converter/schema" \
    "$tensorflow/tensorflow/compiler/mlir/lite/schema"; do
    [ "$tree" = "$litert/tflite/converter/schema" ] || [ -d "$tree" ] || continue
    for name in schema conversion_metadata; do
        regenerate "$tree/$name.fbs" "$tree/${name}_generated.h"
    done
done

config="$litert/tflite/acceleration/configuration"
if [ -f "$config/configuration.proto" ]; then
    "$flatc" --proto -o "$scratch" "$config/configuration.proto"
    sed 's/tflite\.proto/tflite/g' "$scratch/configuration.fbs" > "$scratch/renamed.fbs"
    mv "$scratch/renamed.fbs" "$scratch/configuration.fbs"
    regenerate "$scratch/configuration.fbs" "$config/configuration_generated.h"
fi

legacy="$litert/tflite/experimental/acceleration/configuration/configuration_generated.h"
if [ -f "$legacy" ] && [ -f "$config/configuration_generated.h" ]; then
    cmp -s "$config/configuration_generated.h" "$legacy" || cp "$config/configuration_generated.h" "$legacy"
fi
