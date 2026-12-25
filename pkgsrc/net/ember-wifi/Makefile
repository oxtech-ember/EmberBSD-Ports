# EmberBSD: Qt 6 Wi-Fi tray manager for wpa_supplicant.
DISTNAME= EmberBSD-Examples
PKGNAME= ember-wifi-0.1.0
PKGREVISION= 6
CATEGORIES= net
MASTER_SITES= ${MASTER_SITE_GITHUB:=oxtech-ember/}
GITHUB_PROJECT= EmberBSD-Examples
GITHUB_TAG= 7e9f7320d7fb4fe218ae2460665300df4d075a27
WRKSRC= ${WRKDIR}/${GITHUB_PROJECT}-${GITHUB_TAG}/desktop/ember-wifi

HOMEPAGE= https://github.com/oxtech-ember/EmberBSD-Examples/tree/${GITHUB_TAG}/desktop/ember-wifi
COMMENT= Qt 6 tray Wi-Fi manager for wpa_supplicant
LICENSE= 2-clause-bsd

USE_LANGUAGES= c c++
USE_CXX_FEATURES= c++17
TEST_TARGET= test
# Keep the RUNPATH from the pkgsrc link wrapper. CMake install-time
# RPATH_CHANGE fails when that wrapper RUNPATH differs from BUILD_RPATH.
CMAKE_CONFIGURE_ARGS+= -DCMAKE_SKIP_INSTALL_RPATH:BOOL=ON
CMAKE_CONFIGURE_ARGS+= -DCMAKE_SKIP_RPATH:BOOL=FALSE

BUILDLINK_API_DEPENDS.kf6-kdbusaddons+= kf6-kdbusaddons>=6.31.0
BUILDLINK_API_DEPENDS.qt6-qtbase+= qt6-qtbase>=6.12.1

.include "../../sysutils/kf6-kdbusaddons/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	7	# base: EmberBSD 11.2; above the published cross nb6.
.endif

.include "../../mk/bsd.pkg.mk"
