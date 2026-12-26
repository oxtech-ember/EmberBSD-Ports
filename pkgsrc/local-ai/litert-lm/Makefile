# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	LiteRT-LM-0.21.0
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	local-ai
MASTER_SITES=	${MASTER_SITE_GITHUB:=google-ai-edge/}
GITHUB_PROJECT=	LiteRT-LM
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/google-ai-edge/LiteRT-LM/
COMMENT=	LiteRT-LM CPU language model engine and command-line client
LICENSE=	apache-2.0 AND mit

ONLY_FOR_PLATFORM=	NetBSD-*-aarch64*
USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++20
CMAKE_REQD+=		3.25
BUILD_TARGET=		ember-litert-lm
INSTALLATION_DIRS=	bin share/licenses/litert-lm

.include "../../mk/bsd.prefs.mk"

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DEMBER_LM_VERSION=${PKGVERSION_NOREV}
CMAKE_CONFIGURE_ARGS+=	-DEMBER_LITERT_PREFIX=${BUILDLINK_DIR}
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_FULLY_DISCONNECTED=ON
CMAKE_CONFIGURE_ARGS+=	-DEMBER_HOST_PROTOC=${PROTOC_FOR_BUILD}
CMAKE_CONFIGURE_ARGS+=	-DEMBER_HOST_FLATC=${FLATC_FOR_BUILD}
CMAKE_CONFIGURE_ARGS+=	-DEMBER_LITERT_SOURCE_DIR=${BUILDLINK_DIR}/share/litert-source

post-extract:
	${CP} ${FILESDIR}/CMakeLists.txt ${FILESDIR}/*.cmake ${FILESDIR}/engine-cli.cc ${WRKSRC}/

do-install:
	${SETENV} DESTDIR=${DESTDIR:Q} ${CMAKE} --install ${WRKSRC}/${CMAKE_BUILD_DIR} --component EmberLiteRt
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/litert-lm/
	${INSTALL_DATA} ${FILESDIR}/LICENSE.cli ${DESTDIR}${PREFIX}/share/licenses/litert-lm/

BUILDLINK_DEPMETHOD.litert-runtime=	build
BUILDLINK_DEPMETHOD.flatbuffers=	build
BUILDLINK_DEPMETHOD.libhighway=	build
BUILDLINK_DEPMETHOD.libsais=	build
.include "../../devel/libsais/buildlink3.mk"
.include "../../graphics/libhighway/buildlink3.mk"
.include "../../archivers/minizip-ng/buildlink3.mk"
.include "../../devel/abseil/buildlink3.mk"
.include "../../devel/flatbuffers/buildlink3.mk"
.include "../../devel/flatbuffers/host-flatc.mk"
.include "../../devel/litert/buildlink3.mk"
.include "../../devel/protobuf/buildlink3.mk"
.include "../../devel/protobuf/host-protoc.mk"
.include "../../devel/re2/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../local-ai/litert-runtime/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../textproc/sentencepiece/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
