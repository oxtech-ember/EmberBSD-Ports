#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Check the actual upstream CMake files before and after the Ports patches.
set -eu
if [ "$#" -lt 4 ]; then
    echo "Usage: $0 UPSTREAM_SOURCE PATCHED_SOURCE UTHASH_SOURCE WORK_DIR [CMAKE_ARG ...]" >&2
    exit 2
fi
upstream=$1
patched=$2
uthash=$3
work=$4
shift 4
cmake=${CMAKE:-cmake}
for path in "$upstream/CMakeLists.txt" "$patched/CMakeLists.txt" "$uthash/src/uthash.h"; do
    [ -f "$path" ] || { echo "Missing input: $path" >&2; exit 2; }
done
[ ! -e "$work" ] || { echo "WORK_DIR must not exist: $work" >&2; exit 2; }
mkdir -p "$work/fixture"
work=$(cd "$work" && pwd)
upstream=$(cd "$upstream" && pwd)
patched=$(cd "$patched" && pwd)
uthash=$(cd "$uthash" && pwd)
# CMake's disabled-package switch gives a deterministic missing system package.
"$cmake" -S "$upstream" -B "$work/upstream-missing" "$@" \
    -DUSE_SYSTEM_UTHASH=ON -DCMAKE_DISABLE_FIND_PACKAGE_UTHash=ON \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > "$work/upstream-missing.log" 2>&1
grep -F "$upstream/uthash" "$work/upstream-missing/compile_commands.json" > /dev/null
if "$cmake" -S "$patched" -B "$work/patched-missing" "$@" \
    -DUSE_SYSTEM_UTHASH=ON -DCMAKE_DISABLE_FIND_PACKAGE_UTHash=ON \
    > "$work/patched-missing.log" 2>&1; then
    echo "FAIL: the patched project accepted a disabled system uthash" >&2
    exit 1
fi
grep -F 'REQUIRED' "$work/patched-missing.log" > /dev/null
grep -F 'UTHash' "$work/patched-missing.log" > /dev/null
# Import each real FindUTHash module and inspect its exported include contract.
cat > "$work/fixture/CMakeLists.txt" <<'CMAKE'
cmake_minimum_required(VERSION 3.16)
project(UTHashIncludeContract NONE)
list(PREPEND CMAKE_MODULE_PATH "${MODULE_SOURCE}/cmake")
find_package(UTHash REQUIRED)
get_target_property(actual UTHash::UTHash INTERFACE_INCLUDE_DIRECTORIES)
if(NOT actual STREQUAL UTHash_INCLUDE_DIR)
    message(FATAL_ERROR "UTHash imported '${actual}', expected '${UTHash_INCLUDE_DIR}'")
endif()
CMAKE
for variant in upstream patched; do
    case "$variant" in upstream) source=$upstream ;; patched) source=$patched ;; esac
    "$cmake" -S "$work/fixture" -B "$work/$variant-include" \
        -DMODULE_SOURCE="$source" -DUTHash_INCLUDE_DIR="$uthash/src" \
        > "$work/$variant-include.log" 2>&1
done
"$cmake" -S "$patched" -B "$work/patched-system" "$@" \
    -DUSE_SYSTEM_UTHASH=ON -DUTHash_INCLUDE_DIR="$uthash/src" \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > "$work/patched-system.log" 2>&1
grep -F "$uthash/src" "$work/patched-system/compile_commands.json" > /dev/null
if grep -F "$patched/uthash" "$work/patched-system/compile_commands.json" > /dev/null; then
    echo 'The system build selected the bundled uthash directory' >&2
    exit 1
fi
"$cmake" -S "$patched" -B "$work/patched-bundled" "$@" \
    -DUSE_SYSTEM_UTHASH=OFF -DCMAKE_DISABLE_FIND_PACKAGE_UTHash=ON \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > "$work/patched-bundled.log" 2>&1
grep -F "$patched/uthash" "$work/patched-bundled/compile_commands.json" > /dev/null
echo 'PASS: the system selection requires and uses the supplied uthash directory.'
echo 'PASS: the bundled selection uses the upstream uthash directory.'
