#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu
[ "$#" = 2 ] || { echo 'Usage: check-float16-source.sh WORK PREPARED_ORT_SOURCE' >&2; exit 2; }
work=$1 source=$2
common=${COMMON_PREFIX:-/usr/pkg}
tests=$(CDPATH= cd "$(dirname "$0")" && pwd -P)
: "${CXX:?Set CXX to the selected SDK C++ compiler.}"
"$CXX" -std=c++20 -Wall -Wextra -Werror -I "$source/include/onnxruntime" -I "$common/include" \
    "$tests/float16-source.cpp" -o "$work/float16-source-contract"
"$work/float16-source-contract"
