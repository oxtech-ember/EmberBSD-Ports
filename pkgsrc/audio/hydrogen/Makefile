# Upstream: Hydrogen 1.2.7, https://github.com/hydrogen-music/Hydrogen

DISTNAME=	hydrogen-1.2.7
CATEGORIES=	audio
MASTER_SITES=	${MASTER_SITE_GITHUB:=hydrogen-music/}
GITHUB_PROJECT=	Hydrogen
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://hydrogen-music.org/
COMMENT=	Real-time drum machine and sequencer
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
USE_TOOLS+=	pkg-config
CMAKE_GENERATOR=	ninja
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_MANDIR=man
CMAKE_CONFIGURE_ARGS+=	-DWANT_QT6=ON
CMAKE_CONFIGURE_ARGS+=	-DWANT_DEBUG=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_CPPUNIT=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_INTEGRATION_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_LIBARCHIVE=ON
CMAKE_CONFIGURE_ARGS+=	-DWANT_LADSPA=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_OSC=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_OSS=ON
CMAKE_CONFIGURE_ARGS+=	-DWANT_JACK=ON
CMAKE_CONFIGURE_ARGS+=	-DWANT_PULSEAUDIO=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_PORTAUDIO=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_PORTMIDI=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_LRDF=OFF
CMAKE_CONFIGURE_ARGS+=	-DWANT_RUBBERBAND=OFF

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; \
	${FIND} bin/h2cli bin/h2player bin/hydrogen include/hydrogen \
	lib share/hydrogen share/applications share/metainfo \
	share/icons/hicolor/scalable/apps man/man1 \
	\( -type f -o -type l \) -print | ${SORT};

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../devel/qt6-qttools/host-tools.mk"
.endif

.include "../../devel/cmake/build.mk"
.include "../../archivers/libarchive/buildlink3.mk"
.include "../../audio/jack/buildlink3.mk"
.include "../../audio/libsndfile/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
