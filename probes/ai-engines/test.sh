#!/bin/sh
# SPDX-License-Identifier: MIT
# Build native consumers against one installed Ports prefix.
set -eu
[ "$#" = 1 ] || { echo 'Usage: test.sh WORK' >&2; exit 2; }
work=$1
recipe=$(CDPATH= cd "$(dirname "$0")" && pwd -P)
common=${COMMON_PREFIX:-/usr/pkg}
case "$work" in /*) ;; *) exit 2;; esac
case "$common" in /*) ;; *) exit 2;; esac
: "${CC:?Set CC to the SDK C compiler.}"
: "${CXX:?Set CXX to the SDK C++ compiler.}"
[ -f "$work/fixtures/silero_vad.onnx" ] && [ -f "$work/fixtures/test.wav" ] || exit 2
export PKG_CONFIG_LIBDIR="$common/lib/pkgconfig:$common/share/pkgconfig"
unset PKG_CONFIG_PATH LD_LIBRARY_PATH LD_PRELOAD
build=$work/test-build
cmake -S "$recipe/tests" -B "$build" -G Ninja \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="$common" \
    -Donnxruntime_DIR="$common/lib/cmake/onnxruntime" -DAI_DATA="$work/fixtures"
cmake --build "$build"
ctest --test-dir "$build" --output-on-failure
for client in onnx-contract silero-contract; do
    output=$work/logs/$client.linkage
    ldd "$build/runtime/$client" > "$output"
    if grep -q 'not found' "$output" || ! grep -F "$common/lib/libonnxruntime.so" "$output" >/dev/null; then
        echo "Check the shared libraries of $client." >&2
        exit 1
    fi
done
if [ -n "${PORTS_ORT_SOURCE:-}" ]; then
    COMMON_PREFIX="$common" sh "$recipe/tests/check-float16-source.sh" "$work" "$PORTS_ORT_SOURCE"
    sh "$recipe/tests/check-netbsd-cpu-source.sh" "$work" "$PORTS_ORT_SOURCE"
fi
