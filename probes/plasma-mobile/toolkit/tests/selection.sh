#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD; AI-assisted toolkit selection regression.
set -eu
[ "$#" -eq 2 ] || { echo "Usage: $0 TOOLKIT_DIRECTORY NEW_WORK" >&2; exit 2; }
toolkit=$(CDPATH= cd -- "$1" && pwd)
recipes=$(CDPATH= cd -- "$toolkit/../../../pkgsrc" && pwd)
mkdir "$2"
work=$(CDPATH= cd -- "$2" && pwd)
make=${BMAKE:-bmake}
command -v "$make" >/dev/null 2>&1 || {
    echo 'BSD make is required for the toolkit selection test.' >&2; exit 2;
}
# Test the production selection blocks. External pkgsrc includes are omitted:
# these cases check version/recipe selection, not full native recipe parsing.
cat "$recipes/meta-pkgs/qt6/version.mk" > "$work/qt.mk"
sed '/^\.include /d' "$recipes/meta-pkgs/qt6/Makefile.common" >> "$work/qt.mk"
cat "$recipes/meta-pkgs/kde/kf6-version.mk" > "$work/kf.mk"
sed '/^\.include /d' "$recipes/meta-pkgs/kde/kf6.mk" >> "$work/kf.mk"
sed '/^\.include /d' "$recipes/meta-pkgs/kde/plasma6.mk" > "$work/plasma.mk"
cat > "$work/Makefile" <<'MAKE'
.include "${FAMILY}.mk"
all:
	@if test -n '${PKG_FAIL_REASON:U}'; then printf '%s\n' '${PKG_FAIL_REASON}'; exit 1; fi
	@test '${QTVERSION:U6.12.1}' = 6.12.1
	@test '${KF6VER:U6.33.0}' = 6.33.0
.if ${FAMILY} == "plasma"
	@test '${PLASMAVER}' = '6.8.4'
.if ${PLASMA6_DATA_ONLY:Uno:tl} == "yes"
	@test -z '${KDE_USE_SDK_GENERATOR:U}'
.else
	@test '${KDE_USE_SDK_GENERATOR}' = 'yes'
.endif
.endif
	@test -z '${GCC_REQD:U}'
MAKE
# Only the version families use these three shared selectors. Dependencies
# such as PipeWire, KDE applications and Boost retain their own recipe versions.
sh "$toolkit/validate.sh" --recipes "$toolkit" "$recipes" > "$work/recipes.txt"
# These modules must remain selectable even if a manifest row is removed.
# Their upstream recipes use the same Qt version and cannot keep older inputs.
for recipe in lang/qt6-qtscxml www/qt6-qthttpserver graphics/qt6-qtlottie \
    net/qt6-qtgrpc net/qt6-qtremoteobjects www/qt6-qtwebchannel \
    graphics/qt6-qtdatavis3d graphics/qt6-qt3d; do
    grep -qxF "$recipe" "$work/recipes.txt"
    for cross in yes no; do
        (cd "$work" && "$make" -r -m / FAMILY=qt PKGPATH="$recipe" \
            USE_CROSS_COMPILE="$cross") < /dev/null
    done
done
while IFS= read -r recipe; do
    case "$recipe" in
        */qt6-*) family=qt ;;
        */plasma6-*|sysutils/kup) family=plasma ;;
        */kf6-*|graphics/breeze-icons) family=kf ;;
        *) continue ;;
    esac
    (cd "$work" && "$make" -r -m / FAMILY="$family" PKGPATH="$recipe") < /dev/null
done < "$work/recipes.txt"
# Upstream qtbase SQL driver recipes share the prepared qtbase source.
for recipe in databases/qt6-odbc databases/qt6-psql; do
    (cd "$work" && "$make" -r -m / FAMILY=qt PKGPATH="$recipe") < /dev/null ||
        { echo "Prepared recipe rejected: $recipe" >&2; exit 1; }
done
# Qt WebEngine is selected from upstream pkgsrc.
"$make" -C "$work" -r -m / FAMILY=qt PKGPATH=www/qt6-qtwebengine
if "$make" -C "$work" -r -m / FAMILY=qt PKGPATH=x11/qt6-unprepared > "$work/unprepared-qt.log" 2>&1; then exit 1; fi
grep -q 'is not prepared in the Plasma toolkit' "$work/unprepared-qt.log"
if (cd "$work" && "$make" -r -m / FAMILY=kf PKGPATH=devel/kf6-unprepared) > "$work/unprepared-kf.log" 2>&1; then exit 1; fi
grep -q 'is not prepared in the Plasma toolkit' "$work/unprepared-kf.log"
if (cd "$work" && "$make" -r -m / FAMILY=qt PKGPATH=x11/qt6-qtbase QTVERSION=6.11.2) > "$work/old-qt.log" 2>&1; then exit 1; fi
grep -q 'requires QTVERSION=6.12.1' "$work/old-qt.log"
if (cd "$work" && "$make" -r -m / FAMILY=kf PKGPATH=devel/kf6-kconfig KF6VER=6.30.0) > "$work/old-kf.log" 2>&1; then exit 1; fi
grep -q 'requires KF6VER=6.33.0' "$work/old-kf.log"
# A new consumer must use the same release without registration.
for data_only in yes no; do
    "$make" -C "$work" -r -m / FAMILY=plasma PKGPATH=x11/plasma6-new \
        PLASMA6_DATA_ONLY="$data_only"
done
if "$make" -C "$work" -r -m / FAMILY=plasma PKGPATH=x11/plasma6-new \
    PLASMAVER=0.0.0 > "$work/old-plasma.log" 2>&1; then exit 1; fi
grep -q 'requires PLASMAVER=6.8.4' "$work/old-plasma.log"
for family in kf plasma; do
for cross in yes no; do
    "$make" -C "$work" -r -m / FAMILY="$family" PKGPATH=devel/kf6-ki18n \
        USE_CROSS_COMPILE="$cross" -V '${CMAKE_CONFIGURE_ARGS}' > "$work/dirs-$cross.log"
    if [ "$cross" = yes ]; then
        grep -q -- '-DKDE_INSTALL_APP_TEMPLATES=ON' "$work/dirs-$cross.log"
    fi
    for item in QTPLUGINDIR:plugins QMLDIR:qml QTMETATYPESDIR:metatypes QTQCHDIR:doc; do
        value="-DKDE_INSTALL_${item%:*}=qt6/${item#*:}"
        if [ "$cross" = yes ]; then
            grep -q -- "$value" "$work/dirs-$cross.log"
        else
            ! grep -q -- "$value" "$work/dirs-$cross.log"
        fi
    done
done
done
echo 'PASS: toolkit recipe/version selection and target KDE install directories; full native pkgsrc parsing remains required'
