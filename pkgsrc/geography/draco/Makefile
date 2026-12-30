# $NetBSD: Makefile,v 1.2 2025/06/07 12:10:58 wiz Exp $

DISTNAME=	draco-1.5.9
CATEGORIES=	geography
MASTER_SITES=	${MASTER_SITE_GITHUB:=google/}
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	gdt@NetBSD.org
HOMEPAGE=	https://github.com/google/draco/
COMMENT=	Point cloud (geospatial) compression library
LICENSE=	apache-2.0	# CLA for inbound

USE_LANGUAGES=	c c++

CMAKE_CONFIGURE_ARGS+=	-DDRACO_TESTS:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DDRACO_JS_GLUE:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DDRACO_UNITY_PLUGIN:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DDRACO_MAYA_PLUGIN:BOOL=OFF

# cmake looks for python, but doesn't seem to use it
TOOL_DEPENDS+=	cmake>=3.12:../../devel/cmake


.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
