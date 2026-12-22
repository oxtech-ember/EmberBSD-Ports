# $NetBSD$

DISTNAME=	soqt-1.6.4-src
PKGNAME=	soqt-1.6.4
PKGREVISION=	1
CATEGORIES=	x11
MASTER_SITES=	https://github.com/coin3d/soqt/releases/download/v1.6.4/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.coin3d.org/
COMMENT=	Qt 6 widgets and viewers for the Coin scene graph library
LICENSE=	modified-bsd

WRKSRC=		${WRKDIR}/soqt
USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config

CMAKE_CONFIGURE_ARGS+=	-DSOQT_BUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DSOQT_USE_QT6=ON
CMAKE_CONFIGURE_ARGS+=	-DSOQT_USE_QT5=OFF
CMAKE_CONFIGURE_ARGS+=	-DHAVE_SPACENAV_SUPPORT=OFF

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../graphics/coin3d/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXi/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
