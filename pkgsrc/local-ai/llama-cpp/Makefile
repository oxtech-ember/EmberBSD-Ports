# EmberBSD: CPU runtime package, based on upstream llama.cpp 1.2.0.
DISTNAME=	llama.cpp-1.2.0
PKGNAME=	llama-cpp-1.2.0
CATEGORIES=	misc
MASTER_SITES=	${MASTER_SITE_GITHUB:=ggml-org/}
GITHUB_PROJECT=	llama.cpp
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ggml-org/llama.cpp
COMMENT=	Local CPU language model inference and HTTP server
LICENSE=	mit AND 2-clause-bsd AND unlicense

AI_PROGRAMS=	llama-cli llama-completion llama-server llama-bench llama-quantize
AI_NOTICES=
HTTP_LICENSE=	${BUILDLINK_DIR}/share/licenses/cpp-httplib/LICENSE
BUILD_TARGET=	${AI_PROGRAMS}

CMAKE_CONFIGURE_ARGS+=	-C ${.CURDIR}/package.cmake
CMAKE_CONFIGURE_ARGS+=	-DLLAMA_BUILD_COMMIT=${GITHUB_TAG}

CMAKE_CONFIGURE_ARGS+=	-DHTTPLIB_LICENSE:FILEPATH=${HTTP_LICENSE:Q}

post-install:
	${INSTALL_DATA} ${HTTP_LICENSE} ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/cpp-httplib-LICENSE

.include "../../www/cpp-httplib/buildlink3.mk"
.include "../cpu.mk"
.include "../../mk/bsd.pkg.mk"
