# $NetBSD: Makefile,v 1.9 2023/10/19 13:10:19 wiz Exp $

DISTNAME=	tomlplusplus-3.5.3
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=marzer/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://marzer.github.io/tomlplusplus/
COMMENT=	TOML library for c++
LICENSE=	mit

USE_LANGUAGES=	c c++
CMAKE_CONFIGURE_ARGS+=	-Dtomlplusplus_BUILD_LIB=ON -DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-Dtomlplusplus_INSTALL=ON -Dtomlplusplus_REGENERATE=OFF

USE_CXX_FEATURES+=	c++17

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
