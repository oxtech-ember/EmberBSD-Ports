# $NetBSD$

VERSION=	2021.01
DISTNAME=	openscad-openscad-${VERSION}
PKGNAME=	openscad-${VERSION}
PKGREVISION=	49
CATEGORIES=	cad
MASTER_SITES=	${MASTER_SITE_GITHUB:=openscad/}
GITHUB_PROJECT=	openscad
GITHUB_TAG=	openscad-${VERSION}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.openscad.org/
COMMENT=	Programmable solid 3D CAD modeller
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
USE_TOOLS+=	bison flex msgfmt pkg-config

# The linked libraries use the Ports zlib provider.
PREFER_PKGSRC+=		zlib

.include "../../mk/bsd.prefs.mk"

# ccache can pass buildlink headers relative to the CMake build directory.
CXXFLAGS+=	-fmacro-prefix-map=../../.buildlink=${PREFIX}
CXXFLAGS+=	-fmacro-prefix-map=${BUILDLINK_DIR}=${PREFIX}

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DOPENSCAD_RELEASE_VERSION:STRING=${VERSION}
CMAKE_CONFIGURE_ARGS+=	-DHEADLESS=OFF -DNULLGL=OFF -DEXPERIMENTAL=OFF

DEPENDS+=	mcad>=2026.11:../../cad/mcad
DEPENDS+=	liberation-ttf>=2.1.5:../../fonts/liberation-ttf

WRKSRC=	${WRKDIR}/${DISTNAME}

post-patch:
	cd ${WRKSRC}/tests && ${SED} -e 's/== 0/-eq 0/' compare-bitmaps.sh > compare-bitmaps.tmp
	cd ${WRKSRC}/tests && ${CAT} compare-bitmaps.tmp > compare-bitmaps.sh

.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/gmp/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../fonts/harfbuzz/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/glew/buildlink3.mk"
.include "../../graphics/opencsg/buildlink3.mk"
.include "../../cad/lib3mf/buildlink3.mk"
.include "../../graphics/glu/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../math/double-conversion/buildlink3.mk"
.include "../../math/cgal/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../math/mpfr/buildlink3.mk"
.include "../../archivers/libzip/buildlink3.mk"
.include "../../textproc/libxml2/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/qt6-qscintilla/buildlink3.mk"
.include "../../devel/qt6-qt5compat/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../graphics/cairo/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../mk/bsd.pkg.mk"
