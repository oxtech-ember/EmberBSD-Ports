#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Resolve one exact installed package identity from a graph selection.
set -eu
test "$#" = 2 || { echo 'Usage: graph-package-name.sh SELECTION PKGPATH' >&2; exit 2; }
case "$1" in /*) ;; *) echo 'SELECTION must be an absolute path' >&2; exit 2;; esac
test -f "$1" || { echo 'SELECTION must be a file' >&2; exit 2; }
name=$(awk -v node="$2" '
    $1 == node { count++; name = $2; if (NF != 2) exit 1 }
    END { if (count != 1) exit 1; print name }
' "$1") || { echo "No unique graph entry for $2" >&2; exit 1; }
case "$name" in *[!A-Za-z0-9+_.-]*|'') echo "Invalid package name for $2" >&2; exit 1;; esac
printf '%s\n' "$name"
