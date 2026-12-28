#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: AI-assisted.
set -eu

: "${TOOLBASE:?Set TOOLBASE to the native host tools prefix}"
: "${SYSROOT:?Set SYSROOT to the target sysroot}"
: "${CROSS_BIN:?Set CROSS_BIN to the target C and C++ compiler directory}"

probe_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
build_dir=${OT_RCP_BUILD_DIR:-"$PWD/build-ot-rcp"}
output=${OT_RCP_OUTPUT:-"$PWD/ot-rcp"}
openthread_source=$TOOLBASE/share/openthread-source
cmake=$TOOLBASE/bin/cmake
ninja=$TOOLBASE/bin/ninja
pkg_info=$TOOLBASE/sbin/pkg_info

if [ ! -f "$openthread_source/CMakeLists.txt" ]; then
    echo "OpenThread source provider not found under TOOLBASE" >&2
    exit 1
fi
for tool in "$cmake" "$ninja" "$pkg_info" "$CROSS_BIN/clang" "$CROSS_BIN/clang++"; do
    if [ ! -x "$tool" ]; then
        echo "Required build tool not found: $tool" >&2
        exit 1
    fi
done
provider_packages=$("$pkg_info" -K "$TOOLBASE/pkgdb" -E 'openthread-source>=0')
provider_count=$(printf '%s\n' "$provider_packages" | awk 'NF { count++ } END { print count + 0 }')
if [ "$provider_count" -ne 1 ]; then
    echo "Expected one installed openthread-source provider" >&2
    exit 1
fi
provider_package=$(printf '%s\n' "$provider_packages" | sed -n '1p')
case "$provider_package" in
    openthread-source-*) ;;
    *) echo "Unexpected openthread-source package name" >&2; exit 1 ;;
esac
source_version=$(printf '%s\n' "$provider_package" | sed -E 's/^openthread-source-//; s/nb[0-9]+$//')
if [ -z "$source_version" ] || [ "$source_version" = "$provider_package" ]; then
    echo "Could not read the installed OpenThread source version" >&2
    exit 1
fi

PATH="$TOOLBASE/bin:$CROSS_BIN:/usr/bin:/bin"
export PATH
CC=$CROSS_BIN/clang
CXX=$CROSS_BIN/clang++
export CC CXX
"$cmake" -S "$probe_dir/rcp-sim" -B "$build_dir" -G Ninja \
    -DCMAKE_MAKE_PROGRAM="$ninja" \
    -DOPENTHREAD_SOURCE_DIR="$openthread_source" \
    -DOT_PACKAGE_VERSION="$source_version" \
    -DCMAKE_SYSTEM_NAME=NetBSD \
    -DCMAKE_SYSTEM_PROCESSOR=aarch64 \
    -DCMAKE_SYSROOT="$SYSROOT" \
    -DCMAKE_PREFIX_PATH="$SYSROOT/usr/pkg" \
    -DCMAKE_FIND_ROOT_PATH="$SYSROOT/usr/pkg" \
    -DCMAKE_FIND_ROOT_PATH_MODE_PROGRAM=NEVER \
    -DCMAKE_FIND_ROOT_PATH_MODE_LIBRARY=ONLY \
    -DCMAKE_FIND_ROOT_PATH_MODE_PACKAGE=ONLY \
    -DCMAKE_FIND_USE_PACKAGE_REGISTRY=OFF \
    -DCMAKE_FIND_USE_SYSTEM_PACKAGE_REGISTRY=OFF \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=/usr/pkg \
    -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON \
    -DCMAKE_INSTALL_RPATH=/usr/pkg/lib \
    -DCMAKE_SHARED_LINKER_FLAGS="-L$SYSROOT/usr/pkg/lib" \
    -DCMAKE_EXE_LINKER_FLAGS="-L$SYSROOT/usr/pkg/lib"
"$cmake" --build "$build_dir" --target ot-rcp
install -d "$(dirname -- "$output")"
install -m 0755 "$build_dir/openthread/examples/apps/ncp/ot-rcp" "$output"
