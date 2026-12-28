#!/bin/sh
# SPDX-License-Identifier: MIT
# Build one consumer against an installed target package.
set -eu
test "$#" -eq 3 || { echo "usage: $0 dbcppp|iso14229|libmodbus|gpsd TARGET_PREFIX OUTPUT" >&2; exit 2; }
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
prefix=$2
out=$3
src=$here/$1/tests
: "${CC:?select the SDK target compiler}"
mkdir "$out"
case "$1" in
dbcppp)
    : "${CXX:?select the SDK target C++ compiler}"
    cp "$src"/*.dbc "$src"/*.kcd "$out"
    "$CC" -std=c11 -I"$prefix/include" -c "$src/c-api.c" -o "$out/c-api.o"
    for name in consumer c-api; do
        case "$name" in
        consumer) input=$src/consumer.cpp ;;
        c-api) input=$out/c-api.o ;;
        esac
        "$CXX" -std=c++17 -I"$prefix/include" "$input" -L"$prefix/lib" \
            -Wl,-rpath,/usr/pkg/lib -ldbcppp -o "$out/$name"
    done
    rm "$out/c-api.o"
    ;;
iso14229)
    "$CC" -std=c11 -D_NETBSD_SOURCE -DUDS_AUTOSELECT_TP=0 -DUDS_SYS=UDS_SYS_UNIX \
        -DUDS_TP_ISOTP_C -I"$prefix/include/iso14229" -I"$prefix/include/isotp" \
        -I"$prefix/include" "$src/consumer.c" -L"$prefix/lib" \
        -liso14229 -lisotp -o "$out/uds"
    ;;
gpsd)
    : "${PKG_CONFIG:?select the SDK pkg-config}"
    cp "$src/gpsd-serial.py" "$out/"
    release=$(PKG_CONFIG_PATH= PKG_CONFIG_LIBDIR="$prefix/lib/pkgconfig" \
        "$PKG_CONFIG" --modversion libgps)
    "$CC" -Wall -Wextra -Werror -DEXPECTED_GPSD_RELEASE=\"$release\" \
        -I"$prefix/include" "$here/robotics-foundations/tests/gpsd.c" \
        -L"$prefix/lib" -Wl,-rpath,/usr/pkg/lib -lgps -lutil -lm -o "$out/gpsd-contract"
    ;;
libmodbus)
    "$CC" -I"$prefix/include" "$src/consumer.c" -L"$prefix/lib" \
        -Wl,-rpath,/usr/pkg/lib -lmodbus -lutil -o "$out/probe"
    ;;
*) exit 2 ;;
esac
