#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted). Execute the installed PowerVR ICD.
set -eu
[ "$#" = 4 ] || { echo 'Usage: run-powervr-offscreen.sh RENDER_NODE NEW_LOG_DIRECTORY MESALIB_PKGNAME LIBDRM_PKGNAME' >&2; exit 2; }
[ "$(uname -s)" = NetBSD ] && [ "$(uname -p)" = aarch64 ] || {
    echo 'Run on EmberBSD/AArch64 with the native PowerVR render node.' >&2; exit 2;
}
[ "${PVR_I_WANT_A_BROKEN_VULKAN_DRIVER:-}" = 1 ] || {
    echo 'Set the upstream experimental PowerVR opt-in explicitly.' >&2; exit 2;
}
pkg_info=$(command -v pkg_info) || { echo 'pkg_info is required.' >&2; exit 2; }
runner=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
manifest=/usr/pkg/share/vulkan/icd.d/powervr_mesa_icd.json
[ -f "$manifest" ] && [ -x "$runner/powervr-offscreen" ]
case "$3" in MesaLib-[0-9]*) ;; *) echo 'Expected a MesaLib package name.' >&2; exit 2;; esac
case "$4" in libdrm-[0-9]*) ;; *) echo 'Expected a libdrm package name.' >&2; exit 2;; esac
for package in "$3" "$4"; do
    case "$package" in *[!A-Za-z0-9+_.-]*|'') echo 'Invalid package name.' >&2; exit 2;; esac
    actual=$("$pkg_info" -q -f "$package" | awk '$1 == "@name" { print $2 }')
    [ "$actual" = "$package" ] || { echo "Expected installed package $package; found: $actual" >&2; exit 2; }
done
mkdir "$2"
logs=$(CDPATH= cd -- "$2" && pwd)
printf '%s\n' "$3" > "$logs/mesa-package.txt"
printf '%s\n' "$4" > "$logs/libdrm-package.txt"
uname -a > "$logs/kernel.txt"
cp "$manifest" "$logs/icd.json"
unset LD_LIBRARY_PATH LD_PRELOAD VK_ICD_FILENAMES VK_ADD_DRIVER_FILES VK_ADDITIONAL_DRIVER_FILES
ldd "$runner/powervr-offscreen" > "$logs/loader.txt"
ldd /usr/pkg/lib/libvulkan_powervr_mesa.so > "$logs/icd-libraries.txt"
export VK_DRIVER_FILES="$manifest" VK_LOADER_DEBUG=error,warn,driver
status=0
/usr/bin/timeout 60 "$runner/powervr-offscreen" "$1" > "$logs/offscreen.stdout" 2> "$logs/offscreen.stderr" || status=$?
printf '%s\n' "$status" > "$logs/exit-status.txt"
cat "$logs/offscreen.stdout"
cat "$logs/offscreen.stderr" >&2
exit "$status"
