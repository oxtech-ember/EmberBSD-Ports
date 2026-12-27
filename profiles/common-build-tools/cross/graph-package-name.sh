#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Check all requested entries before printing names in caller order.
set -eu
[ "$#" -ge 2 ] || { echo 'Usage: graph-package-name.sh SELECTION PKGPATH ...' >&2; exit 2; }
case "$1" in /*) ;; *) echo 'SELECTION must be an absolute path' >&2; exit 2;; esac
selection=$1
shift
awk '
    BEGIN {
        for (i = 1; i < ARGC; ++i) {
            if (ARGV[i] in requested) exit 2
            requested[ARGV[i]] = i
            path[i] = ARGV[i]
            delete ARGV[i]
        }
    }
    $1 in requested {
        if (NF != 2 || $2 !~ /^[[:alnum:]][[:alnum:]+_.-]*-[0-9][[:alnum:]+_.-]*$/) bad = 1
        count[$1]++
        name[$1] = $2
    }
    END {
        for (i = 1; i < ARGC; ++i)
            if (count[path[i]] != 1 || bad) exit 1
        for (i = 1; i < ARGC; ++i) print name[path[i]]
    }
' "$@" < "$selection"
