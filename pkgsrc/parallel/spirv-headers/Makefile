# $NetBSD: Makefile,v 1.12 2026/04/13 13:19:10 kikadf Exp $

# Origin: EmberBSD contributors (AI-assisted); common grammars selected by SPIRV-Tools and glslang.
SPIRV_HEADERS_COMMIT=	fb1379425b16e58dcbdda7be0f8604a7f5cdce78
DISTNAME=	SPIRV-Headers-${SPIRV_HEADERS_COMMIT}
PKGNAME=	spirv-headers-1.202610.0pre20261120
CATEGORIES=	parallel
MASTER_SITES=	-https://codeload.github.com/KhronosGroup/SPIRV-Headers/tar.gz/${SPIRV_HEADERS_COMMIT}
USE_LANGUAGES=	c c++

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/KhronosGroup/SPIRV-Headers
COMMENT=	Headers for translation between SPIR-V and LLVM IR
LICENSE=	mit

PKG_OPTIONS_VAR= PKG_OPTIONS.spirv-headers
PKG_SUPPORTED_OPTIONS+= tests
.include "../../mk/bsd.options.mk"
.if !empty(PKG_OPTIONS:Mtests)
CMAKE_CONFIGURE_ARGS+= -DSPIRV_HEADERS_ENABLE_TESTS=ON
.else
CMAKE_CONFIGURE_ARGS+= -DSPIRV_HEADERS_ENABLE_TESTS=OFF
.endif

PKGCONFIG_OVERRIDE+=	SPIRV-Headers.pc.in

post-install:
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/share/licenses/spirv-headers
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/spirv-headers/LICENSE

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
