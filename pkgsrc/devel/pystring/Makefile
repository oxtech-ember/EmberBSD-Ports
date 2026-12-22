# $NetBSD: Makefile,v 1.2 2026/08/04 20:28:52 wiz Exp $

DISTNAME=	pystring-1.2.0
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=imageworks/}
GITHUB_PROJECT=	pystring
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/imageworks/pystring/
COMMENT=	Python string methods for C++ std::string
LICENSE=	mit

USE_LANGUAGES=	c++
USE_CXX_FEATURES=	c++11

CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
