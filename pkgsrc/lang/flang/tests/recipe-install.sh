#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Configure the real flang 23 source with the recipe's CMake arguments
# against installed LLVM/Clang and a separately installed MLIR. Require the
# recipe to find MLIR through its own prefix, to name only files that exist
# in REPLACE_BASH, to carry no GCC_REQD, and its PLIST and buildlink3.mk to
# list exactly the programs that the install rules install, symlinks included.
# The flang libraries are static and linked into those programs only: no
# install rule may install an archive, the flang C++ headers or the Flang
# CMake package, the PLIST must list exactly the other installed files, and
# the statically linked MLIR must be a build dependency only.
# Only the source elements that the recipe extracts are made available.
# Usage: recipe-install.sh CMAKE LLVM_PREFIX MLIR_PREFIX LLVM_PROJECT_SOURCE NEW_WORK
set -eu
[ "$#" = 5 ] || { echo 'usage: recipe-install.sh CMAKE LLVM_PREFIX MLIR_PREFIX LLVM_PROJECT_SOURCE NEW_WORK' >&2; exit 2; }
cmake=$1 llvm=$2 mlir=$3 project=$4 work=$5
for p in "$cmake" "$llvm" "$mlir" "$project" "$work"; do
	case "$p" in /*) ;; *) echo "not absolute: $p" >&2; exit 2 ;; esac
done
[ -f "$project/flang/tools/flang-driver/CMakeLists.txt" ] || { echo "not an llvm-project source: $project" >&2; exit 2; }
[ -f "$mlir/lib/cmake/mlir/MLIRConfig.cmake" ] || { echo "no MLIR in $mlir" >&2; exit 2; }
[ ! -e "$work" ] || { echo "work must be new: $work" >&2; exit 2; }
here=$(cd "$(dirname "$0")/.." && pwd)
fail=0
src=$work/src/flang
if grep -nE '^[[:space:]]*GCC_REQD[[:space:]]*\+?=' "$here/Makefile"; then
	echo 'FAIL: the recipe pins GCC_REQD'; fail=1
fi
for f in $(sed -n 's/^REPLACE_BASH[+]*=[[:space:]]*//p' "$here/Makefile"); do
	[ -f "$project/flang/$f" ] || { echo "FAIL: REPLACE_BASH names a missing file: $f"; fail=1; }
done
args=$(sed -n 's/^CMAKE_CONFIGURE_ARGS+=[[:space:]]*\(-D[^[:space:]]*\).*/\1/p' "$here/Makefile" |
    grep -v EMBERBSD_MLIR_NATIVE_TOOLS |
    sed -e "s|\${_CROSS_DESTDIR:U}||" -e "s|\${BUILDLINK_PREFIX.mlir}|$mlir|" -e "s|\${BUILDLINK_PREFIX.[a-z]*}|$llvm|")
mkdir "$work" "$work/src"
# lang/llvm/version.mk: EXTRACT_ELEMENTS are PKGBASE, cmake, runtimes, third-party, libc.
cp -R "$project/flang" "$work/src/flang"
for e in cmake runtimes third-party libc; do ln -s "$project/$e" "$work/src/$e"; done
# shellcheck disable=SC2086
if ! "$cmake" -S "$src" -B "$work/b" -G Ninja -DCMAKE_INSTALL_PREFIX=/usr/pkg \
    $args > "$work/configure.log" 2>&1; then
	grep -m3 'Could not find\|CMake Error' "$work/configure.log" || true
	echo 'FAIL: configure'; exit 1
fi
find "$work/b" -name cmake_install.cmake -exec cat {} + |
    sed -n -e 's|.*TYPE EXECUTABLE FILES "[^"]*/bin/\([^"/]*\)".*|bin/\1|p' \
        -e 's|^ *"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/bin/\([^"/]*\)".*|bin/\1|p' \
        -e 's|^ *install_symlink("\([^"]*\)" "[^"]*" "bin".*|bin/\1|p' |
    sort -u > "$work/installed"
grep -qx 'bin/flang' "$work/installed" || { echo 'FAIL: bin/flang is not installed'; fail=1; }
grep '^bin/' "$here/PLIST" | sort -u > "$work/plist"
cmp -s "$work/installed" "$work/plist" ||
	{ echo 'FAIL: PLIST programs differ from the install rules:'; diff "$work/plist" "$work/installed" || true; fail=1; }
find "$work/b" -name cmake_install.cmake -exec cat {} + > "$work/install-rules"
if grep -q 'TYPE STATIC_LIBRARY' "$work/install-rules"; then
	echo "FAIL: static libraries are installed: $(sed -n 's|.*TYPE STATIC_LIBRARY FILES "[^"]*/\([^"/]*\)".*|\1|p' "$work/install-rules" | tr '\n' ' ')"; fail=1
fi
if grep -q 'CMAKE_INSTALL_PREFIX}/include" TYPE DIRECTORY' "$work/install-rules"; then
	echo 'FAIL: the flang C++ headers are installed'; fail=1
fi
if grep -q 'CMAKE_INSTALL_PREFIX}/lib/cmake/flang"' "$work/install-rules"; then
	echo 'FAIL: the Flang CMake package is installed'; fail=1
fi
sed -n 's|.*file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/\([^"]*\)" TYPE FILE FILES "[^"]*/\([^"/]*\)")$|\1/\2|p' \
    "$work/install-rules" | sort -u > "$work/installed-files"
grep -v -e '^bin/' -e '^@' "$here/PLIST" | sort -u > "$work/plist-files"
cmp -s "$work/installed-files" "$work/plist-files" ||
	{ echo 'FAIL: PLIST files differ from the install rules:'; diff "$work/plist-files" "$work/installed-files" || true; fail=1; }
grep -Eq '^BUILDLINK_DEPMETHOD\.mlir\?=[[:space:]]*build$' "$here/Makefile" ||
	{ echo 'FAIL: the statically linked MLIR is a run-time dependency'; fail=1; }
sed -n 's/^BUILDLINK_FILES.flang+=[[:space:]]*//p' "$here/buildlink3.mk" | sort -u > "$work/bl3"
comm -23 "$work/bl3" "$work/installed" > "$work/bl3-missing"
[ ! -s "$work/bl3-missing" ] ||
	{ echo "FAIL: buildlink3.mk names programs that are not installed: $(tr '\n' ' ' < "$work/bl3-missing")"; fail=1; }
[ "$fail" = 0 ] || exit 1
echo "PASS: flang installs $(tr '\n' ' ' < "$work/installed")$(tr '\n' ' ' < "$work/installed-files")and no static library"
