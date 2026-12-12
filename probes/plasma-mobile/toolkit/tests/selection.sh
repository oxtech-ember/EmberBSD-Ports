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
sed '/^\.include /d' "$recipes/meta-pkgs/qt6/Makefile.common" > "$work/qt.mk"
cat "$recipes/meta-pkgs/kde/kf6-version.mk" > "$work/kf.mk"
sed '/^\.include /d' "$recipes/meta-pkgs/kde/kf6.mk" >> "$work/kf.mk"
sed '/^\.include /d' "$recipes/meta-pkgs/kde/plasma6.mk" > "$work/plasma.mk"
cat > "$work/Makefile" <<'MAKE'
.include "${FAMILY}.mk"
all:
	@if test -n '${PKG_FAIL_REASON:U}'; then printf '%s\n' '${PKG_FAIL_REASON}'; exit 1; fi
	@test '${QTVERSION:U6.12.1}' = 6.12.1
	@test '${KF6VER:U6.33.0}' = 6.33.0
	@test '${PLASMAVER:U6.8.3}' = '${EXPECT_PLASMA:U6.8.3}'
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
    case "$recipe" in
        audio/plasma6-ocean-sound-theme|audio/plasma6-oxygen-sounds|\
        audio/plasma6-plasma-pa|devel/plasma6-plasma5support|x11/plasma6-plasma-activities-stats|\
        graphics/plasma6-plasma-workspace-wallpapers|x11/plasma6-kdecoration|\
        devel/plasma6-kwayland|time/plasma6-knighttime|x11/plasma6-kglobalacceld|x11/plasma6-layer-shell-qt|\
        graphics/plasma6-aurorae|graphics/plasma6-breeze|sysutils/plasma6-libksysguard|\
        x11/plasma6-libkscreen|x11/plasma6-libplasma|x11/plasma6-plasma-activities|\
        x11/plasma6-kscreen|\
        misc/plasma6-kwrited|security/plasma6-ksshaskpass|\
        sysutils/plasma6-kmenuedit|\
        sysutils/plasma6-kinfocenter|\
        devel/plasma6-plasma-sdk|\
        x11/plasma6-plasma-integration|\
        sysutils/kup|sysutils/plasma6-milou|x11/plasma6-kscreenlocker|\
        misc/plasma6-xdg-desktop-portal-kde|x11/plasma6-krdp|\
        graphics/plasma6-oxygen|graphics/plasma6-qqc2-breeze-style|multimedia/plasma6-kpipewire|\
        print/plasma6-print-manager|security/plasma6-kwallet-pam|security/plasma6-polkit-kde-agent|\
        sysutils/plasma6-ksystemstats|\
        sysutils/plasma6-plasma-disks|sysutils/plasma6-plasma-firewall|sysutils/plasma6-plasma-thunderbolt|\
        sysutils/plasma6-drkonqi|sysutils/plasma6-plasma-vault|sysutils/plasma6-sddm-kcm|\
        sysutils/plasma6-systemmonitor|www/plasma6-plasma-browser-integration|x11/plasma6-plasma-welcome|\
        misc/plasma6-kde-gtk-config|sysutils/plasma6-kde-cli-tools|x11/plasma6-bluedevil|\
        graphics/plasma6-spectacle|\
        x11/plasma6-discover|\
        x11/plasma6-kdeplasma-addons|\
        graphics/plasma6-breeze-gtk|\
        x11/plasma6-plasma-desktop|\
        x11/plasma6-plasma-workspace|x11/plasma6-union|\
        sysutils/plasma6-systemsettings|\
        sysutils/plasma6-powerdevil|x11/plasma6-kactivitymanagerd|\
        x11/plasma6-kwin|x11/plasma6-kwin-qtwaylandscanner)
            version=6.8.4 ;;
        *) version=6.8.3 ;;
    esac
    (cd "$work" && "$make" -r -m / FAMILY="$family" PKGPATH="$recipe" EXPECT_PLASMA="$version") < /dev/null
done < "$work/recipes.txt"
# Upstream qtbase SQL driver recipes share the prepared qtbase source.
for recipe in databases/qt6-odbc databases/qt6-psql; do
    (cd "$work" && "$make" -r -m / FAMILY=qt PKGPATH="$recipe") < /dev/null ||
        { echo "Prepared recipe rejected: $recipe" >&2; exit 1; }
done
for recipe in www/qt6-qtwebengine x11/qt6-unprepared; do
    if (cd "$work" && "$make" -r -m / FAMILY=qt PKGPATH="$recipe") > "$work/unprepared-${recipe##*/}.log" 2>&1; then
        echo "Unprepared recipe accepted: $recipe" >&2; exit 1
    fi
    grep -q 'is not prepared in the Plasma toolkit' "$work/unprepared-${recipe##*/}.log"
done
if (cd "$work" && "$make" -r -m / FAMILY=kf PKGPATH=devel/kf6-unprepared) > "$work/unprepared-kf.log" 2>&1; then exit 1; fi
grep -q 'is not prepared in the Plasma toolkit' "$work/unprepared-kf.log"
if (cd "$work" && "$make" -r -m / FAMILY=qt PKGPATH=x11/qt6-qtbase QTVERSION=6.11.2) > "$work/old-qt.log" 2>&1; then exit 1; fi
grep -q 'requires QTVERSION=6.12.1' "$work/old-qt.log"
if (cd "$work" && "$make" -r -m / FAMILY=kf PKGPATH=devel/kf6-kconfig KF6VER=6.30.0) > "$work/old-kf.log" 2>&1; then exit 1; fi
grep -q 'requires KF6VER=6.33.0' "$work/old-kf.log"
if (cd "$work" && "$make" -r -m / FAMILY=plasma PKGPATH=x11/plasma6-plasma-nano PLASMAVER=6.7.4) > "$work/old-plasma.log" 2>&1; then exit 1; fi
grep -q 'requires PLASMAVER=6.8.3' "$work/old-plasma.log"
for recipe in audio/plasma6-ocean-sound-theme audio/plasma6-oxygen-sounds \
    audio/plasma6-plasma-pa devel/plasma6-plasma5support x11/plasma6-plasma-activities-stats \
    graphics/plasma6-plasma-workspace-wallpapers x11/plasma6-kdecoration \
    devel/plasma6-kwayland time/plasma6-knighttime x11/plasma6-kglobalacceld x11/plasma6-layer-shell-qt \
    graphics/plasma6-aurorae graphics/plasma6-breeze sysutils/plasma6-libksysguard \
    x11/plasma6-libkscreen x11/plasma6-libplasma x11/plasma6-plasma-activities \
    x11/plasma6-kscreen \
    misc/plasma6-kwrited security/plasma6-ksshaskpass \
    sysutils/plasma6-kmenuedit \
    sysutils/plasma6-kinfocenter \
    devel/plasma6-plasma-sdk \
    x11/plasma6-plasma-integration \
    sysutils/kup sysutils/plasma6-milou x11/plasma6-kscreenlocker \
    misc/plasma6-xdg-desktop-portal-kde x11/plasma6-krdp \
    graphics/plasma6-oxygen graphics/plasma6-qqc2-breeze-style multimedia/plasma6-kpipewire \
    print/plasma6-print-manager security/plasma6-kwallet-pam security/plasma6-polkit-kde-agent \
    sysutils/plasma6-ksystemstats \
    sysutils/plasma6-plasma-disks sysutils/plasma6-plasma-firewall sysutils/plasma6-plasma-thunderbolt \
    sysutils/plasma6-drkonqi sysutils/plasma6-plasma-vault sysutils/plasma6-sddm-kcm \
    sysutils/plasma6-systemmonitor www/plasma6-plasma-browser-integration x11/plasma6-plasma-welcome \
    misc/plasma6-kde-gtk-config sysutils/plasma6-kde-cli-tools x11/plasma6-bluedevil \
    graphics/plasma6-spectacle \
    x11/plasma6-discover \
    x11/plasma6-kdeplasma-addons \
    graphics/plasma6-breeze-gtk \
    x11/plasma6-plasma-desktop \
    x11/plasma6-plasma-workspace x11/plasma6-union \
    sysutils/plasma6-systemsettings \
    sysutils/plasma6-powerdevil x11/plasma6-kactivitymanagerd \
    x11/plasma6-kwin x11/plasma6-kwin-qtwaylandscanner; do
    if (cd "$work" && "$make" -r -m / FAMILY=plasma PKGPATH="$recipe" PLASMAVER=6.8.3) > "$work/old-qualified-plasma.log" 2>&1; then exit 1; fi
    grep -q 'requires PLASMAVER=6.8.4' "$work/old-qualified-plasma.log"
done
if (cd "$work" && "$make" -r -m / FAMILY=plasma PKGPATH=x11/plasma6-plasma-nano PLASMAVER=6.8.4) > "$work/new-unqualified-plasma.log" 2>&1; then exit 1; fi
grep -q 'requires PLASMAVER=6.8.3' "$work/new-unqualified-plasma.log"
if (cd "$work" && "$make" -r -m / FAMILY=plasma PKGPATH=x11/plasma6-unprepared) > "$work/unprepared-plasma.log" 2>&1; then exit 1; fi
grep -q 'is not prepared' "$work/unprepared-plasma.log"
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
