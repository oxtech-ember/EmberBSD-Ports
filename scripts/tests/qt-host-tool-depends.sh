#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Cross Qt consumers take QT_HOST_PATH from the
# native qt6-qtbase TOOL_DEPENDS package, never from an EMBERBSD_*HOST* path.
# Usage: qt-host-tool-depends.sh [BMAKE]
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
bmake=${1:-bmake}
tree=$root/pkgsrc
work=$(mktemp -d "${TMPDIR:-/tmp}/qt-host-tool-depends.XXXXXX")
trap 'rm -rf "$work"' EXIT
printf '.include "%s"\n' "$tree/x11/qt6-qtbase/host-tools.mk" > "$work/case.mk"
"$bmake" -f "$work/case.mk" TOOLBASE=/tool EMBERBSD_QT_HOST_PATH=/wrong \
    NATIVE_OPSYS=Darwin -V '${QT_HOST_PATH}' -V '${TOOL_DEPENDS}' \
    -V '${CMAKE_CONFIGURE_ARGS}' -V '${PKG_FAIL_REASON}' -V '${QTVERSION}' \
    -V QTBASE_NATIVE_REVISION -V QTBASE_NATIVE_DARWIN_REVISION \
    -V QTBASE_RUNTIME_REVISION -V QTBASE_DEVEL_REVISION > "$work/values"
{
    IFS= read -r host_path
    IFS= read -r depends
    IFS= read -r args
    IFS= read -r failure
    IFS= read -r qt_version
    IFS= read -r base_native_rev
    IFS= read -r base_darwin_rev
    IFS= read -r base_runtime_rev
    IFS= read -r base_devel_rev
} < "$work/values"
fail() { echo "FAIL: $*" >&2; exit 1; }
base_host_rev=$base_darwin_rev
[ "$host_path" = /tool/qt6 ] || fail "QT_HOST_PATH is not TOOLBASE/qt6"
[ -n "$qt_version" ] || fail 'shared QTVERSION is empty'
[ "$base_host_rev" = "$base_darwin_rev" ] || fail 'Darwin host-tools use the wrong QtBase revision'
[ "$base_host_rev" != "$base_runtime_rev" ] || fail 'QtBase host-tools use the split runtime revision'
[ "$base_host_rev" != "$base_devel_rev" ] || fail 'QtBase host-tools use the split devel revision'
expected_base_dep="qt6-qtbase>=${qt_version}nb${base_host_rev}:../../x11/qt6-qtbase"
case " $depends " in
*" $expected_base_dep "*) ;;
*) fail 'no native qt6-qtbase TOOL_DEPENDS' ;;
esac
case " $args " in *' -DQT_HOST_PATH:PATH=/tool/qt6 '*) ;; *) fail 'CMake does not get QT_HOST_PATH' ;; esac
case "$args" in *wrong*) fail 'EMBERBSD_QT_HOST_PATH still selects host Qt' ;; esac
[ -z "$failure" ] || fail 'fragment needs host path settings'
# A NetBSD host uses the non-Darwin native variant, independently of the
# cross target's split runtime and SDK revisions.
netbsd_depends=$($bmake -f "$work/case.mk" TOOLBASE=/tool NATIVE_OPSYS=NetBSD \
    -V '${TOOL_DEPENDS}')
case " $netbsd_depends " in
*" qt6-qtbase>=${qt_version}nb${base_native_rev}:../../x11/qt6-qtbase "*) ;;
*) fail 'NetBSD host does not require its current native QtBase package' ;;
esac
old_version_failure=$("$bmake" -f "$work/case.mk" TOOLBASE=/tool \
	NATIVE_OPSYS=Darwin QTVERSION=unsupported -V '${PKG_FAIL_REASON}')
case "$old_version_failure" in
*"require QTVERSION=$qt_version"*) ;;
*) fail 'Qt host tools accept a version outside the shared minimum' ;;
esac
grep -q '^\.include "\.\./\.\./x11/qt6-qtbase/host-tools\.mk"$' "$tree/x11/qt6-qtbase/buildlink3.mk" ||
    fail 'qt6-qtbase/buildlink3.mk does not select native Qt for cross consumers'
# Linguist and Tools CMake packages come from the native qt6-qttools package.
printf '.include "%s"\n' "$tree/devel/qt6-qttools/host-tools.mk" > "$work/case.mk"
"$bmake" -f "$work/case.mk" TOOLBASE=/tool EMBERBSD_QT_HOST_PATH=/wrong \
    NATIVE_OPSYS=Darwin -V '${TOOL_DEPENDS}' -V '${CMAKE_CONFIGURE_ARGS}' \
    -V '${PKG_FAIL_REASON}' -V '${QTVERSION}' -V QTTOOLS_NATIVE_REVISION \
    -V QTTOOLS_HOST_TOOLS_REVISION > "$work/values"
{
    IFS= read -r depends
    IFS= read -r args
    IFS= read -r failure
    IFS= read -r qt_version
    IFS= read -r qttools_native_rev
    IFS= read -r qttools_host_rev
} < "$work/values"
case " $depends " in
*" qt6-qttools>=${qt_version}nb${qttools_host_rev}:../../devel/qt6-qttools "*) ;;
*) fail 'no native qt6-qttools TOOL_DEPENDS for Linguist consumers' ;;
esac
[ "$qttools_host_rev" != "$qttools_native_rev" ] || fail 'QtTools host-tools share the full package revision'
case " $args " in *' -DQt6LinguistTools_DIR:PATH=/tool/qt6/lib/cmake/Qt6LinguistTools '*) ;;
*) fail 'Linguist consumers do not use the TOOLBASE package' ;; esac
case "$args" in *wrong*) fail 'EMBERBSD_QT_HOST_PATH still selects Linguist' ;; esac
[ -z "$failure" ] || fail 'Linguist fragment needs host path settings'
grep -q '^\.include "\.\./\.\./devel/qt6-qttools/host-tools\.mk"$' "$tree/devel/qt6-qttools/linguist.mk" ||
    fail 'cross Linguist consumers do not select the native qt6-qttools package'
if grep -rn 'EMBERBSD_QT_HOST' "$tree" --include='Makefile*' --include='*.mk' --include='*.conf'; then
    fail 'a recipe still reads an EMBERBSD_QT_HOST setting'
fi
echo 'PASS: cross Qt consumers use the native qt6-qtbase TOOL_DEPENDS prefix'

# Qt module generators are host executables, selected only in cross builds.
for module in qtshadertools qtdeclarative qtscxml; do
	case "$module" in
	qtscxml)
		path=lang/qt6-qtscxml
		depends=qt6-qtscxml
		cmake_tool=Qt6ScxmlTools_DIR
		cmake_dir=Qt6ScxmlTools
		cmake_tool2=
		grep -q '^\.include "host-tools\.mk"$' "$tree/$path/Makefile" ||
		    fail 'Qt SCXML does not import the native qscxmlc tool'
		;;
	qtshadertools)
		path=graphics/qt6-qtshadertools
		depends=qt6-qtshadertools
		cmake_tool=Qt6ShaderToolsTools_DIR
		cmake_dir=Qt6ShaderToolsTools
		cmake_tool2=
		;;
	qtdeclarative)
		path=lang/qt6-qtdeclarative
		depends=qt6-qtdeclarative
		cmake_tool=Qt6QmlTools_DIR
		cmake_dir=Qt6QmlTools
		cmake_tool2=Qt6QuickTools_DIR
		cmake_dir2=Qt6QuickTools
		;;
	esac
	printf '.include "%s/%s/host-tools.mk"\n' "$tree" "$path" > "$work/case.mk"
	"$bmake" -f "$work/case.mk" USE_CROSS_COMPILE=yes TOOLBASE=/tool \
	    -V '${TOOL_DEPENDS}' -V '${CMAKE_CONFIGURE_ARGS}' -V '${QTVERSION}' > "$work/values"
	depends_out=$(sed -n '1p' "$work/values")
	args=$(sed -n '2p' "$work/values")
	module_version=$(sed -n '3p' "$work/values")
	case "$depends_out" in *"$depends>=$module_version"*) ;;
	*) fail "cross $depends consumer has no current-version native TOOL_DEPENDS" ;; esac
	case " $depends_out " in *":../../$path "*) ;;
	*) fail "cross $depends consumer has no native module PKGPATH" ;; esac
	case "$args" in
	*"-D$cmake_tool:PATH=/tool/qt6/lib/cmake/$cmake_dir"*) ;;
	*) fail "cross $depends consumer does not select native CMake tools" ;;
	esac
	if [ -n "$cmake_tool2" ]; then
		case "$args" in
		*"-D$cmake_tool2:PATH=/tool/qt6/lib/cmake/$cmake_dir2"*) ;;
		*) fail "cross $depends consumer omits $cmake_tool2" ;;
		esac
	fi
	"$bmake" -f "$work/case.mk" USE_CROSS_COMPILE=no TOOLBASE=/tool \
	    -V '${TOOL_DEPENDS}' > "$work/native-depends"
	case "$(cat "$work/native-depends")" in
	*"$depends>="*) fail "native $depends consumer has a self TOOL_DEPENDS" ;;
	esac
done

# A native QtGui consumer cannot use qtbase's reduced host-tools package.
printf '.include "%s"\n.include "%s"\n' \
	"$tree/x11/qt6-qtbase/full-tools-required.mk" \
	"$tree/x11/qt6-qtbase/full-tools-required.mk" > "$work/case.mk"
native_hook=$("$bmake" -n -f "$work/case.mk" USE_CROSS_COMPILE=no \
	PKG_BUILD_OPTIONS.qt6-qtbase=host-tools FAIL_MSG=false pre-configure 2>&1 || :)
case "$native_hook" in
*'requires full qt6-qtbase with QtGui'*) ;;
*) fail 'native QtGui consumer accepts qtbase host-tools' ;;
esac
case "$native_hook" in
*'requires full qt6-qtbase with QtGui'*'requires full qt6-qtbase with QtGui'*)
	fail 'native full-QtBase guard reports more than once' ;;
esac
cross_hook=$("$bmake" -n -f "$work/case.mk" USE_CROSS_COMPILE=yes \
	PKG_BUILD_OPTIONS.qt6-qtbase=host-tools FAIL_MSG=false pre-configure 2>&1 || :)
case "$cross_hook" in
*'requires full qt6-qtbase with QtGui'*) fail 'cross target QtBase option trips the native provider guard' ;;
esac
full_hook=$("$bmake" -n -f "$work/case.mk" USE_CROSS_COMPILE=no \
	PKG_BUILD_OPTIONS.qt6-qtbase=dbus FAIL_MSG=false pre-configure 2>&1 || :)
case "$full_hook" in
*'requires full qt6-qtbase with QtGui'*) fail 'native full QtBase provider is rejected' ;;
esac
echo 'PASS: Qt module host tools are cross-only; native QtGui consumers require full QtBase'
