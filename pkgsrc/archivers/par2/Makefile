# $NetBSD: Makefile,v 1.41 2026/09/10 09:56:15 adam Exp $

DISTNAME=	par2cmdline-2.0.0
PKGNAME=	${DISTNAME:S/cmdline//}
CATEGORIES=	archivers misc
MASTER_SITES=	${MASTER_SITE_GITHUB:=Parchive/}
GITHUB_PROJECT=	par2cmdline
GITHUB_RELEASE=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/Parchive/par2cmdline
COMMENT=	PAR 2.0 compatible file verification and repair tool
LICENSE=	gnu-gpl-v2

USE_CXX_FEATURES=	c++14
USE_LANGUAGES=		c c++

.include "../../mk/bsd.prefs.mk"
.if ${PKGSRC_RUN_TEST:U:tl} == yes
TEST_TARGET=		test
CMAKE_CONFIGURE_ARGS+=	-DPAR2_BUILD_TESTS=ON
.else
CMAKE_CONFIGURE_ARGS+=	-DPAR2_BUILD_TESTS=OFF
.endif

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
