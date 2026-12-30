# $NetBSD: Makefile,v 1.6 2025/07/21 08:50:22 adam Exp $

DISTNAME=	cppzmq-4.11.0
CATEGORIES=	net
MASTER_SITES=	${MASTER_SITE_GITHUB:=zeromq/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/zeromq/cppzmq
COMMENT=	C++ binding for libzmq
LICENSE=	mit

USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config

# Catch2 tests must not fetch a private dependency during configuration.
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:U:tl} == "yes"
CMAKE_CONFIGURE_ARGS+=	-DCPPZMQ_BUILD_TESTS=OFF
.else
TEST_TARGET=	test
.include "../../devel/catch2/buildlink3.mk"
.endif

.include "../../devel/cmake/build.mk"
.include "../../net/zeromq/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
