# $NetBSD: Makefile,v 1.138 2026/09/02 11:12:22 adam Exp $

DISTNAME=	OpenImageIO-3.2.3.0
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	graphics
MASTER_SITES=	https://github.com/AcademySoftwareFoundation/OpenImageIO/releases/download/v${PKGVERSION_NOREV}/

MAINTAINER=	ryoon@NetBSD.org
HOMEPAGE=	https://openimageio.readthedocs.io/
COMMENT=	C++ library for reading and writing images
LICENSE=	apache-2.0
JPEG_ACCEPTED=	libjpeg-turbo

UNLIMIT_RESOURCES=	datasize virtualsize

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
USE_TOOLS+=	gmake pkg-config
CMAKE_CONFIGURE_ARGS+=	-DOIIO_INTERNALIZE_FMT=OFF # Use the shared fmt package.
CMAKE_CONFIGURE_ARGS+=	-DUSE_CCACHE=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_EXTERNAL_PUGIXML=ON
CMAKE_CONFIGURE_ARGS+=	-DUSE_PYTHON=OFF
# Build the library and command-line tools. Package the optional Qt viewer separately.
CMAKE_CONFIGURE_ARGS+=	-DUSE_QT=OFF
CMAKE_CONFIGURE_ARGS+=	-DOIIO_BUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DOpenImageIO_BUILD_MISSING_DEPS:STRING=
CMAKE_CONFIGURE_ARGS+=	-DOpenImageIO_BUILD_LOCAL_DEPS:STRING=
CMAKE_CONFIGURE_ARGS+=	-DOpenEXR_ROOT=${BUILDLINK_PREFIX.openexr}
CMAKE_CONFIGURE_ARGS+=	-DWebP_ROOT=${BUILDLINK_PREFIX.libwebp}

# We're using cmake...
CHECK_PORTABILITY_SKIP+=	Makefile

PKGCONFIG_OVERRIDE=	src/build-scripts/OpenImageIO.pc.in

.include "../../mk/bsd.prefs.mk"

# Upstream defaults to SSE4.2. The amd64 ABI guarantees only SSE2.
.if ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=		1
CMAKE_CONFIGURE_ARGS+=	-DUSE_SIMD:STRING=sse2
.endif

.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../devel/robin-map/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../devel/libdeflate/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../graphics/opencolorio/buildlink3.mk"
.include "../../graphics/openexr/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/giflib/buildlink3.mk"
.include "../../graphics/libjxl/buildlink3.mk"
.include "../../graphics/libraw/buildlink3.mk"
.include "../../graphics/libwebp/buildlink3.mk"
.include "../../graphics/openjpeg/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../parallel/threadingbuildingblocks/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../textproc/pugixml/buildlink3.mk"
.include "../../mk/atomic64.mk"
.include "../../mk/bsd.pkg.mk"
