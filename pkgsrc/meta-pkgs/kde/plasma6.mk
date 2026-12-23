# $NetBSD: plasma6.mk,v 1.4 2026/09/06 10:23:28 markd Exp $
# Origin: pkgsrc, adapted by EmberBSD (AI-assisted).
.include "../../mk/bsd.prefs.mk"
# Keep the unqualified Plasma release on 6.8.3 during the 6.8.4 update.
_EMBERBSD_PLASMA6_684_RECIPES= audio/plasma6-ocean-sound-theme audio/plasma6-oxygen-sounds \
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
    sysutils/plasma6-milou x11/plasma6-kscreenlocker sysutils/kup \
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
    x11/plasma6-kwin x11/plasma6-kwin-qtwaylandscanner \
    sysutils/plasma6-plasma-setup x11/plasma6-plasma-nano x11/plasma6-plasma-mobile \
    x11/plasma6-plasma-dialer x11/plasma6-plasma-bigscreen x11/plasma6-spacebar \
    x11/plasma6-plasma-keyboard sysutils/plasma6-breeze-grub
.if !empty(_EMBERBSD_PLASMA6_684_RECIPES:M${PKGPATH})
_EMBERBSD_PLASMA6_REQUIRED_VERSION= 6.8.4
.if !defined(PLASMAVER)
PLASMAVER= ${_EMBERBSD_PLASMA6_REQUIRED_VERSION}
.endif
.else
_EMBERBSD_PLASMA6_REQUIRED_VERSION= 6.8.3
.endif
PLASMAVER?= 6.8.3
.if ${PLASMAVER} != ${_EMBERBSD_PLASMA6_REQUIRED_VERSION}
PKG_FAIL_REASON+= "The common toolkit requires PLASMAVER=${_EMBERBSD_PLASMA6_REQUIRED_VERSION}"
.endif
_EMBERBSD_PLASMA6_RECIPES= audio/plasma6-plasma-pa devel/plasma6-kwayland time/plasma6-knighttime \
    x11/plasma6-kdecoration x11/plasma6-kglobalacceld x11/plasma6-layer-shell-qt \
    graphics/plasma6-aurorae \
    graphics/plasma6-breeze \
    x11/plasma6-kscreenlocker \
    x11/plasma6-libkscreen \
    x11/plasma6-libplasma \
    x11/plasma6-plasma-activities x11/plasma6-kwin x11/plasma6-kwin-qtwaylandscanner sysutils/plasma6-milou \
    sysutils/plasma6-libksysguard devel/plasma6-plasma5support \
    x11/plasma6-plasma-activities-stats x11/plasma6-union x11/plasma6-plasma-nano x11/plasma6-plasma-mobile \
    x11/plasma6-plasma-workspace \
    x11/plasma6-plasma-desktop x11/plasma6-kactivitymanagerd \
    x11/plasma6-discover \
    multimedia/plasma6-kpipewire \
    graphics/plasma6-spectacle \
    sysutils/plasma6-systemsettings \
    sysutils/plasma6-kinfocenter \
    sysutils/plasma6-kmenuedit \
    x11/plasma6-kscreen \
    sysutils/plasma6-powerdevil \
    x11/plasma6-kdeplasma-addons \
    sysutils/plasma6-ksystemstats \
    sysutils/plasma6-systemmonitor \
    www/plasma6-plasma-browser-integration \
    devel/plasma6-plasma-sdk \
    misc/plasma6-kwrited \
    security/plasma6-ksshaskpass \
    print/plasma6-print-manager \
    sysutils/plasma6-drkonqi \
    graphics/plasma6-qqc2-breeze-style \
    graphics/plasma6-oxygen \
    audio/plasma6-oxygen-sounds \
    audio/plasma6-ocean-sound-theme \
    graphics/plasma6-plasma-workspace-wallpapers \
    graphics/plasma6-breeze-gtk \
    misc/plasma6-kde-gtk-config \
    sysutils/plasma6-sddm-kcm \
    sysutils/plasma6-plasma-setup \
    x11/plasma6-plasma-keyboard \
    x11/plasma6-plasma-welcome \
    x11/plasma6-krdp \
    sysutils/plasma6-plasma-disks \
    sysutils/plasma6-plasma-vault \
    sysutils/plasma6-flatpak-kcm \
    security/plasma6-kwallet-pam \
    x11/plasma6-bluedevil \
    sysutils/plasma6-plasma-thunderbolt \
    sysutils/plasma6-plasma-firewall \
    sysutils/plasma6-breeze-grub \
    x11/plasma6-plasma-dialer \
    x11/plasma6-spacebar \
    x11/plasma6-plasma-bigscreen \
    misc/plasma6-xdg-desktop-portal-kde \
    security/plasma6-polkit-kde-agent \
    x11/plasma6-plasma-integration \
    sysutils/plasma6-kde-cli-tools sysutils/kup
.if empty(_EMBERBSD_PLASMA6_RECIPES:M${PKGPATH})
PKG_FAIL_REASON+= "Plasma 6 recipe ${PKGPATH} is not prepared in the common toolkit"
.endif
CATEGORIES+= kde
MASTER_SITES= ${MASTER_SITE_KDE:=plasma/${PLASMAVER}/}
EXTRACT_SUFX= .tar.xz
PKGNAME?= plasma6-${DISTNAME}
# Data-only recipes use the Plasma version and source without build tools.
.if ${PLASMA6_DATA_ONLY:Uno:tl} != "yes"
USE_CXX_FEATURES+= c++20
.include "../../meta-pkgs/kde/Makefile.common"

# ECM queries native qtpaths. Its directories must never enter target packages.
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Imported pkg-config targets require real target include/library directories.
CONFIGURE_ENV+= PKG_CONFIG_SYSROOT_DIR=${CROSS_DESTDIR:Q}
# Plasma 6.8 resolves Qt6WaylandClient's third-party Wayland dependency with
# ECM's FindWayland inside the Qt package context, where the pkg-config hints
# do not reach the fallback find_library/find_path calls. Seed the ECM cache
# variables from the cross sysroot so the Qt-internal lookups cannot fail.
CMAKE_CONFIGURE_ARGS+= -DWayland_Client_LIBRARY=${CROSS_DESTDIR}/usr/pkg/lib/libwayland-client.so
CMAKE_CONFIGURE_ARGS+= -DWayland_Client_INCLUDE_DIR=${CROSS_DESTDIR}/usr/pkg/include
CMAKE_CONFIGURE_ARGS+= -DWayland_Server_LIBRARY=${CROSS_DESTDIR}/usr/pkg/lib/libwayland-server.so
CMAKE_CONFIGURE_ARGS+= -DWayland_Server_INCLUDE_DIR=${CROSS_DESTDIR}/usr/pkg/include
CMAKE_CONFIGURE_ARGS+= -DWayland_Cursor_LIBRARY=${CROSS_DESTDIR}/usr/pkg/lib/libwayland-cursor.so
CMAKE_CONFIGURE_ARGS+= -DWayland_Cursor_INCLUDE_DIR=${CROSS_DESTDIR}/usr/pkg/include
CMAKE_CONFIGURE_ARGS+= -DWayland_Egl_LIBRARY=${CROSS_DESTDIR}/usr/pkg/lib/libwayland-egl.so
CMAKE_CONFIGURE_ARGS+= -DWayland_Egl_INCLUDE_DIR=${CROSS_DESTDIR}/usr/pkg/include
CMAKE_CONFIGURE_ARGS+= -DKDE_INSTALL_APP_TEMPLATES=ON
CMAKE_CONFIGURE_ARGS+= -DKDE_INSTALL_QTPLUGINDIR=qt6/plugins
CMAKE_CONFIGURE_ARGS+= -DKDE_INSTALL_QMLDIR=qt6/qml
CMAKE_CONFIGURE_ARGS+= -DKDE_INSTALL_QTMETATYPESDIR=qt6/metatypes
CMAKE_CONFIGURE_ARGS+= -DKDE_INSTALL_QTQCHDIR=qt6/doc
.endif
.endif # PLASMA6_DATA_ONLY
