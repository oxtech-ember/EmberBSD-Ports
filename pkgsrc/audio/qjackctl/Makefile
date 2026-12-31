# Upstream: QjackCtl 1.0.6, https://qjackctl.sourceforge.io/

DISTNAME=	qjackctl-1.0.6
CATEGORIES=	audio
MASTER_SITES=	${MASTER_SITE_SOURCEFORGE:=qjackctl/}
EXTRACT_USING=	bsdtar

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://qjackctl.sourceforge.io/
COMMENT=	Qt control panel for the JACK audio server
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
USE_TOOLS+=	pkg-config
CMAKE_GENERATOR=	ninja
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_MANDIR=man
CMAKE_CONFIGURE_ARGS+=	-DCONFIG_QT6=1
CMAKE_CONFIGURE_ARGS+=	-DCONFIG_ALSA_SEQ=0
CMAKE_CONFIGURE_ARGS+=	-DCONFIG_PORTAUDIO=0
CMAKE_CONFIGURE_ARGS+=	-DCONFIG_COREAUDIO=0

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; \
	${FIND} bin/qjackctl man/man1/qjackctl.1 man/fr/man1/qjackctl.1 \
	share/applications share/metainfo share/icons/hicolor \
	share/qjackctl \( -type f -o -type l \) -print | ${SORT};

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../devel/qt6-qttools/host-tools.mk"
.endif

.include "../../devel/cmake/build.mk"
.include "../../audio/jack/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../sysutils/dbus/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
