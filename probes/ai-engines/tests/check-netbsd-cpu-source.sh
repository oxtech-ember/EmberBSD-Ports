#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu
[ "$#" = 2 ] || { echo 'Usage: check-netbsd-cpu-source.sh WORK PREPARED_ORT_SOURCE' >&2; exit 2; }
work=$1 source=$2
tests=$(CDPATH= cd "$(dirname "$0")" && pwd -P)
: "${CXX:?Set CXX to the selected SDK C++ compiler.}"
"$CXX" -std=c++20 -Wall -Wextra -Werror -pthread -I "$source/onnxruntime" \
    "$tests/netbsd-cpu-source.cpp" -o "$work/netbsd-cpu-source-contract"
"$work/netbsd-cpu-source-contract"
