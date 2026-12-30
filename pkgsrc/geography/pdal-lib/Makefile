# $NetBSD: Makefile,v 1.53 2026/09/02 19:02:28 wiz Exp $

DISTNAME=	PDAL-2.10.2-src
PKGNAME=	${DISTNAME:S/PDAL/pdal-lib/:S/-src//}
PKGREVISION=	2
CATEGORIES=	geography
MASTER_SITES=	${MASTER_SITE_GITHUB:=PDAL/}
GITHUB_PROJECT=	PDAL
GITHUB_RELEASE=	${PKGVERSION_NOREV}
EXTRACT_SUFX=	.tar.bz2

MAINTAINER=	thomas.orgis@uni-hamburg.de
HOMEPAGE=	https://pdal.io/
COMMENT=	Point Data Abstraction Library
LICENSE=	modified-bsd

USE_CXX_FEATURES=	c++17 filesystem
USE_LANGUAGES=		c c++
USE_TOOLS+=		gmake pkg-config

# For Darwin
# PDAL's cross build requires a native generator using the same headers.
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
TOOL_DEPENDS+=	nlohmann-json-[0-9]*:../../textproc/nlohmann-json
TOOL_DEPENDS+=	utf8-cpp-[0-9]*:../../textproc/utf8-cpp
CMAKE_CONFIGURE_ARGS+=	-DDIMBUILDER_EXECUTABLE:FILEPATH=${WRKDIR}/dimbuilder

pre-configure:
	cd ${WRKSRC} && ${NATIVE_CXX} ${NATIVE_CPPFLAGS} ${NATIVE_CXXFLAGS} \
	    -std=c++17 -I. -I${EMBERBSD_CROSS_HOST_PREFIX}/include \
	    -include cmake/json-alias.hpp dimbuilder/DimBuilder.cpp \
	    pdal/util/Utils.cpp ${NATIVE_LDFLAGS} -o ${WRKDIR}/dimbuilder
.endif

post-extract:
	${CP} ${FILESDIR}/json-alias.hpp ${WRKSRC}/cmake/

.for dir in eigen gtest h3 lazperf nanoflann nlohmann schema-validator utfcpp
EXTRACT_OPTS_TAR+=	--exclude=${DISTNAME}/vendor/${dir}
.endfor
EXTRACT_OPTS_TAR+=	--exclude=${DISTNAME}/test/data

PKGCONFIG_OVERRIDE+=	apps/pdal.pc.in
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON -DWITH_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_COMPLETION=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_LZMA=ON -DWITH_ZLIB=ON -DWITH_ZSTD=ON

.include "../../archivers/xz/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../geography/gdal-lib/buildlink3.mk"
.include "../../geography/h3/buildlink3.mk"
.include "../../geography/laz-perf/buildlink3.mk"
.include "../../geography/libgeotiff/buildlink3.mk"
.include "../../lang/libunwind/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../math/nanoflann/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../textproc/libxml2/buildlink3.mk"
.include "../../textproc/json-schema-validator/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../textproc/utf8-cpp/buildlink3.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
