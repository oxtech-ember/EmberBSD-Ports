#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
#
# Usage: BMAKE=bmake cross-config-paths.sh PKGSRC MAKECONF
#
# numpy/__config__.py records the Python that ran Meson and the BLAS and
# LAPACK directories from pkg-config. In a cross build these are the build
# machine Python under TOOLBASE and directories in the sysroot, so the
# work-directory reference check stopped the cross package. Install a
# __config__.py with the build paths in the recipe's DESTDIR, run the
# recipe's post-install substitution, and require the target Python and
# target prefix, with no build machine path left.
set -eu
[ "$#" -eq 2 ] || { echo "Usage: $0 PKGSRC MAKECONF" >&2; exit 2; }
recipe=$1/math/py-numpy makeconf=$2
tmp=$(mktemp -d "${TMPDIR:-/tmp}/numpy-config.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
bm() { MAKECONF=$makeconf "${BMAKE:-bmake}" -C "$recipe" MAKECONF="$makeconf" \
	SKIP_DEPENDS=yes WRKDIR="$tmp/w" "$@" </dev/null; }
[ "$(bm -V '${USE_CROSS_COMPILE:Uno:tl}' 2>/dev/null)" = yes ] ||
	{ echo "$0: select a MAKECONF for a cross build" >&2; exit 2; }
v() { bm -V "\${$1}" 2>/dev/null; }
buildpy=$(v TOOL_PYTHONBIN) targetpy=$(v PYTHONBIN) sysroot=$(v _CROSS_DESTDIR)
prefix=$(v PREFIX) toolbase=$(v TOOLBASE)
case $buildpy:$sysroot in
/?*:/?*) ;;
*) echo "$0: no build Python or sysroot" >&2; exit 2 ;;
esac
[ "$buildpy" != "$targetpy" ] || { echo "$0: build and target Python are the same" >&2; exit 2; }
cfg=$(v DESTDIR)$prefix/$(v PYSITELIB)/numpy/__config__.py
mkdir -p "$(v WRKSRC)" "$(dirname "$cfg")"
# Exercise the generated Python, compiler, and library metadata.
cat > "$cfg" <<CFG
CONFIG = _cleanup(
    {
        "Compilers": {
            "c": {
                "args": r"-O2, -ffile-prefix-map=$tmp/obj=., -ffile-prefix-map=$sysroot=, -DNDEBUG",
                "linker args": r"-Wl,-zrelro, -ffile-prefix-map=$toolbase=$toolbase",
            },
            "c++": {
                "args": r"-fdebug-prefix-map=$tmp/obj=.",
                "linker args": r"-fmacro-prefix-map=$sysroot=, -Wl,-znow",
            },
        },
        "Build Dependencies": {
            "blas": {
                "include directory": r"$sysroot$prefix/include/netlib",
                "lib directory": r"$sysroot$prefix/lib",
                "pc file directory": r"$sysroot$prefix/lib/pkgconfig",
            },
        },
        "Python Information": {
            "path": r"$buildpy",
            "version": "3.15",
        },
    }
)
CFG
# Reproduce both stale files from the wheel installer.
"$buildpy" -m compileall -q -o 0 -o 1 "$cfg"
if ! bm numpy-cross-config >"$tmp/log" 2>&1; then
	echo "FAIL: the recipe could not update numpy/__config__.py"
	exit 1
fi
# Compare the installed bytecode with a clean compilation for the target.
"$buildpy" - "$cfg" "$prefix/$(v PYSITELIB)/numpy/__config__.py" <<'PYTEST'
from importlib.util import cache_from_source
import marshal
from pathlib import Path
import sys

source, target = sys.argv[1:]
for level in (0, 1):
    cache = Path(cache_from_source(source, optimization=level or ""))
    code = marshal.loads(cache.read_bytes()[16:])
    expected = compile(Path(source).read_bytes(), target, "exec", optimize=level)
    if code.co_filename != target or code != expected:
        raise SystemExit(f"FAIL: stale or non-target bytecode in {cache.name}")
PYTEST
fail=0
for ref in "$toolbase" "$sysroot" "$tmp/obj" "-prefix-map="; do
	if grep -F -- "$ref" "$cfg" >/dev/null; then
		echo "FAIL: __config__.py still names $ref:"
		grep -F -- "$ref" "$cfg" | sed 's/^/  /'
		fail=1
	fi
done
grep -F "\"path\": r\"$targetpy\"," "$cfg" >/dev/null ||
	{ echo "FAIL: __config__.py does not name the target Python $targetpy"; fail=1; }
grep -F "\"include directory\": r\"$prefix/include/netlib\"," "$cfg" >/dev/null ||
	{ echo "FAIL: __config__.py lost the target BLAS include directory"; fail=1; }
for args in '-O2, -DNDEBUG' '-Wl,-zrelro' '-Wl,-znow' ''; do
	grep -F "r\"$args\"," "$cfg" >/dev/null ||
		{ echo "FAIL: incorrect compiler flags after substitution: $args"; fail=1; }
done
[ "$fail" = 0 ] || exit 1
echo "PASS: cross numpy/__config__.py names $targetpy and $prefix"
