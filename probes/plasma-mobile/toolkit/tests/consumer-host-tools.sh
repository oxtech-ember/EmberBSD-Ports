#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Keep Qt local to its consumers and pass the native Wayland scanner.
set -eu
[ "$#" = 2 ] || { echo "Usage: $0 TOOLKIT_PROFILE NEW_WORK" >&2; exit 2; }
profile=$1 work=$2
: "${BMAKE:?Set the native bmake executable}"
case "$profile:$work" in /*:/*) ;; *) echo 'Absolute paths required' >&2; exit 2;; esac
mkdir "$work"
for order in before after unset; do
    {
        printf '%s\n' 'BSD_PKG_MK=yes' 'EMBERBSD_COMMON_GRAPHICS_CROSS=yes'
        printf '%s\n' 'EMBERBSD_COMMON_TOOLS=yes' 'EMBERBSD_COMMON_GRAPHICS=yes' 'EMBERBSD_COMMON_MEDIA=yes'
        if [ "$order" = before ]; then
            printf 'EMBERBSD_WAYLAND_SCANNER=%s/wayland tools/scanner\n' "$work"
        fi
        printf '.include "%s"\n' "$profile"
        if [ "$order" = after ]; then
            printf 'EMBERBSD_WAYLAND_SCANNER=%s/wayland tools/scanner\n' "$work"
        fi
        printf 'all:\n\t@printf '\''%%s\\n'\'' ${CMAKE_CONFIGURE_ARGS}\n'
    } > "$work/$order.mk"
    for cross in yes no; do
        "$BMAKE" -f "$work/$order.mk" "USE_CROSS_COMPILE=$cross" > "$work/$order-$cross.log"
        if [ "$cross" = yes ] && [ "$order" != unset ]; then
            printf '%s\n' "-DWaylandScanner_EXECUTABLE=$work/wayland tools/scanner" > "$work/expected"
        else
            printf '\n' > "$work/expected"
        fi
        cmp "$work/expected" "$work/$order-$cross.log"
    done
done
echo 'PASS: the profile passes only the selected Wayland scanner to cross builds'
