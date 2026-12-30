# $NetBSD: Makefile,v 1.6 2026/07/01 09:41:44 wiz Exp $
#
# for bug reports, use https://github.com/Deutsches-Klimarechenzentrum/libaec

DISTNAME=	libaec-1.1.8
CATEGORIES=	archivers
MASTER_SITES=	${MASTER_SITE_GITHUB:=Deutsches-Klimarechenzentrum/}
GITHUB_PROJECT=	libaec
GITHUB_RELEASE=	v${PKGVERSION_NOREV}

MAINTAINER=	bacon@NetBSD.org
HOMEPAGE=	https://gitlab.dkrz.de/dkrz-sw/libaec
COMMENT=	Adaptive entropy coding library
LICENSE=	2-clause-bsd

CONFLICTS=	szip-[0-9]*

USE_CC_FEATURES=	c99
USE_LANGUAGES=		c
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
