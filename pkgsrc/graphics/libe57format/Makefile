# $NetBSD$

DISTNAME=	libE57Format-3.5.0
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	graphics
MASTER_SITES=	${MASTER_SITE_GITHUB:=asmaloney/}
GITHUB_PROJECT=	libE57Format
GITHUB_TAG=	v${PKGVERSION_NOREV}
DIST_SUBDIR=	libE57Format

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/asmaloney/libE57Format
COMMENT=	Library for reading and writing E57 point cloud files
LICENSE=	boost-license

USE_LANGUAGES=	c++

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DE57_BUILD_SHARED:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DE57_BUILD_TEST:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DE57_RELEASE_LTO:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DE57_USE_EXTERNAL_CRCPP:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DCRCPP_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/include
CMAKE_CONFIGURE_ARGS+=	-DE57_INSTALL_CMAKEDIR:STRING=lib/cmake/e57format
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR:STRING=lib

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"

.include "../../textproc/xerces-c/buildlink3.mk"
.include "../../devel/crcpp/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
