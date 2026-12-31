DISTNAME=	GPXSee-16.21
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	geography
MASTER_SITES=	${MASTER_SITE_GITHUB:=tumic0/}
GITHUB_PROJECT=	GPXSee
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.gpxsee.org/
COMMENT=	GPS log file viewer and analyzer
LICENSE=	gnu-gpl-v3

USE_LANGUAGES=		c++
USE_CXX_FEATURES=	c++17
MAKE_ENV+=		INSTALL_ROOT=${DESTDIR}
QMAKE=			${QT6_QMAKE}

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../devel/qt6-qttools/host-tools.mk"
GPXSEE_LRELEASE=	${QT_HOST_PATH}/bin/lrelease
.else
TOOL_DEPENDS+=		qt6-qttools-[0-9]*:../../devel/qt6-qttools
GPXSEE_LRELEASE=	${QTDIR}/bin/lrelease
.endif

do-configure:
	cd ${WRKSRC} && ${GPXSEE_LRELEASE} lang/*.ts
	cd ${WRKSRC} && ${QMAKE} PREFIX=${PREFIX} gpxsee.pro

.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../geography/qt6-qtpositioning/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../x11/qt6-qtserialport/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../mk/bsd.pkg.mk"
