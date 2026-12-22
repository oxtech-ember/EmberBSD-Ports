# $NetBSD$

DISTNAME=	coin-4.0.10-src
PKGNAME=	coin3d-4.0.10
CATEGORIES=	graphics
MASTER_SITES=	https://github.com/coin3d/coin/releases/download/v4.0.10/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.coin3d.org/
COMMENT=	Open Inventor scene graph library for interactive 3D graphics
LICENSE=	modified-bsd

WRKSRC=		${WRKDIR}/coin
USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config

CMAKE_CONFIGURE_ARGS+=	-DCOIN_BUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_EXTERNAL_EXPAT=ON
CMAKE_CONFIGURE_ARGS+=	-DUSE_SUPERGLU=OFF
CMAKE_CONFIGURE_ARGS+=	-DHAVE_SOUND=OFF
.for lib in FONTCONFIG FREETYPE LIBBZIP2 ZLIB GLU
CMAKE_CONFIGURE_ARGS+=	-D${lib}_RUNTIME_LINKING=OFF
.endfor

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../archivers/bzip2/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/glu/buildlink3.mk"
.include "../../textproc/expat/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
