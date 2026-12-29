# $NetBSD$

DISTNAME=	muparser-2.3.5
PKGNAME=	${DISTNAME:S/-/-200./}
CATEGORIES=	math
MASTER_SITES=	${MASTER_SITE_GITHUB:=beltoforion/}
GITHUB_TAG=	v${DISTNAME:S/^muparser-//}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://beltoforion.de/en/muparser
COMMENT=	Fast math parser library for C and C++
LICENSE=	2-clause-bsd

USE_LANGUAGES=		c c++
USE_CXX_FEATURES+=	c++20

CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_OPENMP=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_SAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
