# $NetBSD$

DISTNAME=	podofo-1.1.3
CATEGORIES=	print
MASTER_SITES=	${MASTER_SITE_GITHUB:=podofo/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/podofo/podofo/
COMMENT=	Library to work with the PDF file format
LICENSE=	gnu-lgpl-v2 AND gnu-gpl-v2

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17

# The CMake project requires CMake 3.23 and C++17.
CMAKE_REQD+=	3.23
GCC_REQD+=	9

USE_TOOLS+=	pkg-config

# Skip examples and tests when building the shared library.
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_BUILD_LIB_ONLY:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_WITH_LTO:BOOL=OFF
# Keep the optional ICC profile support enabled, as in the previous recipe.
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_WITH_LCMS2:BOOL=ON
# Keep public headers and compiled libraries on the same Ports providers.
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_DEVENDOR_FMT:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_DEVENDOR_TCBSPAN:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_DEVENDOR_DATE:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_DEVENDOR_FASTFLOAT:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_DEVENDOR_UTF8CPP:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DPODOFO_DEVENDOR_UTF8PROC:BOOL=ON

# Use the staged FreeType headers and library for the selected target.
CMAKE_CONFIGURE_ARGS+=	-DFREETYPE_INCLUDE_DIR_ft2build:PATH=${BUILDLINK_DIR}/include/freetype2
CMAKE_CONFIGURE_ARGS+=	-DFREETYPE_INCLUDE_DIR_freetype2:PATH=${BUILDLINK_DIR}/include/freetype2
CMAKE_CONFIGURE_ARGS+=	-DFREETYPE_LIBRARY_RELEASE:FILEPATH=${BUILDLINK_DIR}/lib/libfreetype.${SHLIB_EXT}

SUBST_CLASSES+=		utf8cpp
SUBST_STAGE.utf8cpp=	pre-configure
SUBST_MESSAGE.utf8cpp=	Use the public header installed by utf8-cpp
SUBST_FILES.utf8cpp=	src/podofo/main/*.cpp src/podofo/private/*.cpp src/podofo/private/*.h
SUBST_SED.utf8cpp=	-e 's,<utf8cpp/utf8.h>,<utf8.h>,g'

PKGCONFIG_OVERRIDE+=	src/podofo/libpodofo.pc.in

.include "../../devel/cmake/build.mk"
.include "../../converters/utf8proc/buildlink3.mk"
.include "../../devel/tcb-span/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/lcms2/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
.include "../../math/fast_float/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../textproc/libxml2/buildlink3.mk"
.include "../../textproc/utf8-cpp/buildlink3.mk"
.include "../../time/howardhinnant-date/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
