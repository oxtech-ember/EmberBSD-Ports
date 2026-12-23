# $NetBSD: plasma6.mk,v 1.4 2026/09/06 10:23:28 markd Exp $
# Origin: pkgsrc, adapted by EmberBSD (AI-assisted).
.include "../../mk/bsd.prefs.mk"

_EMBERBSD_PLASMA6_REQUIRED_VERSION= 6.8.4
PLASMAVER?= ${_EMBERBSD_PLASMA6_REQUIRED_VERSION}
.if "${PLASMAVER}" != "${_EMBERBSD_PLASMA6_REQUIRED_VERSION}"
PKG_FAIL_REASON+= "The common toolkit requires PLASMAVER=${_EMBERBSD_PLASMA6_REQUIRED_VERSION}"
.endif

CATEGORIES+= kde
MASTER_SITES= ${MASTER_SITE_KDE:=plasma/${PLASMAVER}/}
EXTRACT_SUFX= .tar.xz
PKGNAME?= plasma6-${DISTNAME}
# Data-only recipes use the Plasma version and source without build tools.
.if ${PLASMA6_DATA_ONLY:Uno:tl} != "yes"
KDE_USE_SDK_GENERATOR= yes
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
