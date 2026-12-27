#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
# Standalone probes run before a pkgsrc environment exists. Read only a
# literal release from its owner. Never evaluate make syntax as shell code.
set -eu
pkgsrc=$(dirname "$0")/../../pkgsrc
case ${1-} in
mesa) file=$pkgsrc/graphics/MesaLib/mesa-source.mk key=MESA_SOURCE_VERSION= prefix= ;;
llvm) file=$pkgsrc/lang/llvm/version.mk key=LLVM_VERSION= prefix= ;;
meson|cppcheck|wayland-protocols) file=$pkgsrc/devel/$1/Makefile key=DISTNAME= prefix=$1- ;;
*) echo "Usage: $0 llvm|mesa|meson|cppcheck|wayland-protocols" >&2; exit 2 ;;
esac
version=
while read -r field value rest; do
    [ "$field" = "$key" ] || continue
    if [ -n "$version" ] || [ -n "$rest" ]; then
        echo "Ambiguous $key in $file" >&2
        exit 1
    fi
    case $value in
    "$prefix"*) version=${value#"$prefix"} ;;
    *) exit 1 ;;
    esac
done < "$file"
case $version in
''|*[!0-9.]*|.*|*.|*..*) echo "Invalid release in $file" >&2; exit 1 ;;
esac
printf '%s\n' "$version"
