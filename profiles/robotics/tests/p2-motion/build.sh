#!/bin/sh
set -eu

usage()
{
	echo "usage: build.sh --prefix ABS_USR_PKG --sysroot ABS_SYSROOT --cxx ABS_CXX --output ABS_FILE [--cmake PATH] [--pkg-config PATH]" >&2
}

prefix=
sysroot=
cxx=
output=
cmake=${CMAKE:-cmake}
pkg_config=${PKG_CONFIG:-pkg-config}

while [ "$#" -gt 0 ]; do
	case "$1" in
	--prefix|--sysroot|--cxx|--output|--cmake|--pkg-config)
		[ "$#" -ge 2 ] || { usage; exit 2; }
		option=$1
		value=$2
		shift 2
		case "$option" in
		--prefix) prefix=$value ;;
		--sysroot) sysroot=$value ;;
		--cxx) cxx=$value ;;
		--output) output=$value ;;
		--cmake) cmake=$value ;;
		--pkg-config) pkg_config=$value ;;
		esac
		;;
	--help|-h) usage; exit 0 ;;
	*) usage; exit 2 ;;
	esac
done

require_absolute()
{
	case "$2" in
	/*) ;;
	*) echo "$1 must be an absolute path" >&2; exit 2 ;;
	esac
}
require_absolute prefix "$prefix"
require_absolute sysroot "$sysroot"
require_absolute cxx "$cxx"
require_absolute output "$output"

[ -d "$prefix" ] || { echo "missing installed prefix: $prefix" >&2; exit 2; }
[ -d "$sysroot" ] || { echo "missing target sysroot: $sysroot" >&2; exit 2; }
[ -x "$cxx" ] || { echo "missing C++ compiler: $cxx" >&2; exit 2; }
command -v "$cmake" >/dev/null 2>&1 || { echo "missing CMake: $cmake" >&2; exit 2; }
command -v "$pkg_config" >/dev/null 2>&1 || { echo "missing pkg-config: $pkg_config" >&2; exit 2; }
[ -f "$prefix/lib/pkgconfig/ompl.pc" ] || {
	echo "missing OMPL pkg-config metadata under $prefix" >&2; exit 2;
}

recipe_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
build_dir=${output}.cmake-build
mkdir -p "$(dirname -- "$output")"

export PKG_CONFIG_LIBDIR="$prefix/lib/pkgconfig:$prefix/share/pkgconfig"
export PKG_CONFIG_SYSROOT_DIR="$sysroot"
unset PKG_CONFIG_PATH

"$cmake" -S "$recipe_dir" -B "$build_dir" -G Ninja \
	-DCMAKE_BUILD_TYPE=Release \
	-DCMAKE_CXX_COMPILER="$cxx" \
	-DCMAKE_SYSROOT="$sysroot" \
	-DCMAKE_SYSTEM_NAME=NetBSD \
	-DCMAKE_SYSTEM_PROCESSOR=aarch64 \
	-DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY \
	-DPKG_CONFIG_EXECUTABLE="$pkg_config" \
	-DMOTION_PREFIX="$prefix"
"$cmake" --build "$build_dir" --target p2-motion-check
cp "$build_dir/p2-motion-check" "$output"
echo "Built $output"
