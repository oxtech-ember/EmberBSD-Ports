#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Host test of the pointer motion frame rules in
# patches/patch-wscons-zz-motion-frames: the X and Y of one kernel report
# become one libinput motion event.  Usage: sh tests/motion-frames.sh [patch]
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
patch=${1:-$here/../patches/patch-wscons-zz-motion-frames}
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT HUP INT TERM
awk '
    /^\+.*wscons-motion-frame begin/ { on = 1; next }
    /^\+.*wscons-motion-frame end/   { on = 0; next }
    on && /^\+/ { print substr($0, 2) }
' "$patch" > "$out/motion-frame-extract.h"
[ -s "$out/motion-frame-extract.h" ] || { echo "no motion frame code in $patch" >&2; exit 1; }
"${CC:-cc}" -std=c11 -Wall -Wextra -Werror -I"$out" "$here/motion-frames.c" -o "$out/t"
"$out/t"
