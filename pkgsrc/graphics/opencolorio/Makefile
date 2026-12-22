# $NetBSD: Makefile,v 1.21 2026/05/14 11:15:01 adam Exp $

DISTNAME=	OpenColorIO-2.6.0
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	graphics
MASTER_SITES=	${MASTER_SITE_GITHUB:=AcademySoftwareFoundation/}
GITHUB_PROJECT=	OpenColorIO
GITHUB_RELEASE=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://opencolorio.org/
COMMENT=	Color management solution
LICENSE=	modified-bsd AND mit

USE_CC_FEATURES=	c99
USE_CXX_FEATURES=	c++17
USE_LANGUAGES=		c c++
USE_TOOLS+=		gmake pkg-config

CMAKE_CONFIGURE_ARGS+=	-DOCIO_BUILD_APPS:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DOCIO_BUILD_PYTHON:BOOL=OFF
# Only use pkgsrc dependencies
CMAKE_CONFIGURE_ARGS+=	-DOCIO_INSTALL_EXT_PACKAGES:STRING=NONE

.include "../../mk/bsd.prefs.mk"

.if ${MACHINE_ARCH} == "i386"
CMAKE_CONFIGURE_ARGS+=	-DOCIO_USE_SIMD:BOOL=OFF
.endif

.if ${MACHINE_ARCH} != "x86_64"
CMAKE_CONFIGURE_ARGS+=	-DOCIO_BUILD_ENABLE_OPTIMIZATIONS_SSE:BOOL=OFF
.endif

PKGCONFIG_OVERRIDE+=	src/OpenColorIO/res/OpenColorIO.pc.in

# The library does not need the OpenGL test and viewer dependencies.
CMAKE_CONFIGURE_ARGS+=	-DOCIO_BUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DOCIO_BUILD_GPU_TESTS=OFF

.if ${OPSYS} == "Darwin" && ${MACHINE_ARCH} == "aarch64"
.include "../../devel/sse2neon/buildlink3.mk"
.endif
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../archivers/minizip-ng/buildlink3.mk"
.include "../../devel/pystring/buildlink3.mk"
BUILDLINK_API_DEPENDS.zlib+=	zlib>=1.2.13
.include "../../devel/zlib/buildlink3.mk"
.include "../../math/imath/buildlink3.mk"
BUILDLINK_API_DEPENDS.expat+=	expat>=2.6.0
.include "../../textproc/expat/buildlink3.mk"
.include "../../textproc/yaml-cpp/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
