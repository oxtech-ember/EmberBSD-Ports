#!/bin/sh
set -eu
if [ "$#" -ne 2 ]; then
	echo "usage: run-installed.sh ABSOLUTE_PREFIX ABSOLUTE_BUILD_DIR" >&2
	exit 2
fi
case "$1:$2" in
/*:/*) ;;
*) echo "prefix and build directory must be absolute" >&2; exit 2 ;;
esac
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cmake -S "$src" -B "$2" -G Ninja -DOPENVINS_PREFIX="$1"
cmake --build "$2"
ctest --test-dir "$2" --output-on-failure
