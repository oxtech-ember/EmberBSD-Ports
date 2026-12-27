#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Read a graph selection on the target before changing the package database.
set -eu
test "$#" = 3 || { echo 'Usage: graph-name.sh SELECTION PKGPATH PACKAGE' >&2; exit 2; }
name=$(awk -v node="$2" '
    $1 == node { count++; name = $2; if (NF != 2) exit 1 }
    END { if (count != 1) exit 1; print name }
' "$1") || { echo "No unique graph entry for $2" >&2; exit 1; }
case "$name" in
    *[!A-Za-z0-9+_.-]*) exit 1 ;;
    "${2##*/}"-[0-9]*) ;;
    *) exit 1 ;;
esac
contents=$(pkg_info -q -f "$3")
actual=$(printf '%s\n' "$contents" | awk '$1 == "@name" { print $2 }')
test "$actual" = "$name" || { echo "Expected $name, got $actual" >&2; exit 1; }
printf '%s\n' "$name"
