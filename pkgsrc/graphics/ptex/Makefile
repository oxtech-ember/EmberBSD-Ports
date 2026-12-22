# $NetBSD: Makefile,v 1.4 2023/11/07 17:56:55 nros Exp $

DISTNAME=	ptex-2.5.4
CATEGORIES=	graphics
MASTER_SITES=	${MASTER_SITE_GITHUB:=wdas/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://ptex.us/
COMMENT=	Per-Face Texture Mapping for Production Rendering
LICENSE=	modified-bsd # with slightly changes spelling

USE_LANGUAGES=	c c++

CMAKE_CONFIGURE_ARGS+=	-DPTEX_SHA=${PKGVERSION_NOREV}
CMAKE_CONFIGURE_ARGS+=	-DPTEX_VER=${PKGVERSION_NOREV}

CMAKE_CONFIGURE_ARGS+=	-DPTEX_BUILD_DOCS=OFF
CMAKE_CONFIGURE_ARGS+=	-DPTEX_BUILD_STATIC_LIBS=OFF

TEST_TARGET=	test

TEST_ENV+=	LD_LIBRARY_PATH=${WRKSRC}/src/ptex/

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"

.include "../../devel/libdeflate/buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
