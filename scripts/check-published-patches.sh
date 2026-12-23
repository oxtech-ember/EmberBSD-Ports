#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Check publication inputs for the complete recipe layers in pkgsrc/ and
# pkgsrc/export.conf.
set -eu
[ "$#" -le 1 ] || { echo "Usage: $0 [PORTS_REPOSITORY]" >&2; exit 2; }
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "${PYTHON:-python3}" -I -B "$here/check-published-patches.py" \
    "${1:-$here/..}"
