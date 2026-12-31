# $NetBSD: Makefile,v 1.14 2024/04/15 09:25:06 adam Exp $

DISTNAME=	libsigc++-3.8.1
PKGNAME=	${DISTNAME:S/-/3-/}
CATEGORIES=	devel gnome
MASTER_SITES=	https://github.com/libsigcplusplus/libsigcplusplus/releases/download/${PKGVERSION_NOREV}/
EXTRACT_SUFX=	.tar.xz

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/libsigcplusplus/libsigcplusplus
COMMENT=	Type-safe callback system for C++ programs
LICENSE=	gnu-lgpl-v2.1

USE_CXX_FEATURES+=	c++17
USE_LANGUAGES=		c c++
USE_TOOLS+=		gm4 pkg-config
MESON_ARGS+=		-Dbuild-examples=false
.if !make(test)
MESON_ARGS+=		-Dbuild-tests=false
.endif
PKGCONFIG_OVERRIDE=	sigc++.pc.in

TEST_ENV+=	LD_LIBRARY_PATH=${WRKSRC}/output/sigc++
# for Darwin
TEST_ENV+=	DYLD_LIBRARY_PATH=${WRKSRC}/output/sigc++

.include "../../devel/meson/build.mk"
.include "../../mk/bsd.pkg.mk"
