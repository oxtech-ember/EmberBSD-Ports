# $NetBSD$

DISTNAME=	lib3mf-2.5.0
CATEGORIES=	cad
MASTER_SITES=	${MASTER_SITE_GITHUB:=3MFConsortium/}
GITHUB_PROJECT=	lib3mf
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/3MFConsortium/lib3mf
COMMENT=	3D Manufacturing Format library
LICENSE=	2-clause-bsd

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DLIB3MF_BUILD_SHARED=ON
CMAKE_CONFIGURE_ARGS+=	-DLIB3MF_BUILD_WASM=OFF
CMAKE_CONFIGURE_ARGS+=	-DLIB3MF_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_INCLUDED_ZLIB=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_INCLUDED_LIBZIP=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_INCLUDED_FASTFLOAT=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_INCLUDED_CPPBASE64=OFF
CMAKE_CONFIGURE_ARGS+=	-DCPPBASE64_INCLUDE_DIR=${BUILDLINK_DIR}/include/cpp-base64
CMAKE_CONFIGURE_ARGS+=	-DCPPBASE64_LIBRARY=${BUILDLINK_DIR}/lib/libcppbase64.so

.include "../../archivers/libzip/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../devel/cpp-base64/buildlink3.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/zlib/buildlink3.mk"
.include "../../math/fast_float/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
