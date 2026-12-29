# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
WAMR_VERSION=	2.4.6
DISTNAME=	wasm-micro-runtime-WAMR-${WAMR_VERSION}
PKGNAME=	wamr-${WAMR_VERSION}
CATEGORIES=	lang
MASTER_SITES=	-https://codeload.github.com/wasm-micro-runtime/wasm-micro-runtime/tar.gz/refs/tags/WAMR-${WAMR_VERSION}

HOMEPAGE=	https://github.com/wasm-micro-runtime/wasm-micro-runtime
COMMENT=	WebAssembly Micro Runtime interpreter and library
LICENSE=	apache-2.0

WRKSRC=		${WRKDIR}/${DISTNAME}
CONFIGURE_DIR=	product-mini/platforms/freebsd

USE_LANGUAGES=	c c++
CMAKE_CONFIGURE_ARGS+=	-DWAMR_BUILD_INTERP=1
CMAKE_CONFIGURE_ARGS+=	-DWAMR_BUILD_AOT=0
CMAKE_CONFIGURE_ARGS+=	-DWAMR_BUILD_JIT=0
CMAKE_CONFIGURE_ARGS+=	-DWAMR_BUILD_FAST_JIT=0
CMAKE_CONFIGURE_ARGS+=	-DWAMR_BUILD_LIBC_BUILTIN=1
CMAKE_CONFIGURE_ARGS+=	-DWAMR_BUILD_LIBC_WASI=1
CMAKE_CONFIGURE_ARGS+=	-DWAMR_BUILD_SIMD=0
# NetBSD mremap has different arguments. Use the portable memory path.
CMAKE_CONFIGURE_ARGS+=	-DMREMAP_EXISTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib

INSTALLATION_DIRS+=	share/licenses/wamr
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/wamr/LICENSE

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
