# SPDX-License-Identifier: MIT
# Origin: EmberBSD (AI-assisted), based on the official ONNX Runtime release.
DISTNAME=	onnxruntime-1.32.0
PKGREVISION=	4
CATEGORIES=	math
MASTER_SITES=	-https://codeload.github.com/microsoft/onnxruntime/tar.gz/refs/tags/v1.32.0

HOMEPAGE=	https://onnxruntime.ai/
COMMENT=	Shared ONNX Runtime C/C++ API with optional WebGPU plugin
LICENSE=	mit AND apache-2.0 AND modified-bsd AND boost-license AND mpl-2.0
PATCH_STRIP=	-p1

USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++20
USE_TOOLS+=		gmake
CHECK_PORTABILITY_SKIP+=	onnxruntime/test/python/transformers/benchmark_mha.sh
CMAKE_REQD+=		3.28
CONFIGURE_DIR=		cmake
BUILD_TARGET=		onnxruntime onnxruntime_providers_shared
PLIST_VARS+=		webgpu
PYTHON_FOR_BUILD_ONLY=	tool
PYTHON_VERSIONS_INCOMPATIBLE=	27 38 39
CMAKE_CONFIGURE_ARGS+=	-C ${.CURDIR}/features.cmake
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DPython_EXECUTABLE=${TOOL_PYTHONBIN}
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_FULLY_DISCONNECTED=ON
CMAKE_CONFIGURE_ARGS+=	-Donnxruntime_USE_FULL_PROTOBUF=ON

.include "../../mk/bsd.prefs.mk"
.include "options.mk"

post-extract:
	${MKDIR} ${WRKSRC}/onnxruntime/core/platform/netbsd
	${CP} ${FILESDIR}/netbsd-device_discovery.cc \
	    ${WRKSRC}/onnxruntime/core/platform/netbsd/device_discovery.cc

pre-configure:
	${TOOL_PYTHONBIN} ${FILESDIR}/prepare-flatbuffers.py ${WRKSRC:Q} ${FLATC_FOR_BUILD:Q}

# Install only ORT's top-level rules; shared dependencies belong to Ports.
# Upstream only installs the WebGPU plugin target when BUILD_SHARED_LIB is
# OFF; with the shared plugin EP we copy the module ourselves.
do-install:
	cd ${WRKSRC}/${CONFIGURE_DIR}/${CMAKE_BUILD_DIR} && \
	    ${SETENV} ${INSTALL_ENV} cmake -DCMAKE_INSTALL_LOCAL_ONLY=ON -P cmake_install.cmake
.if !empty(PKG_OPTIONS:Mwebgpu)
	${INSTALL_LIB} \
	    ${WRKSRC}/${CONFIGURE_DIR}/${CMAKE_BUILD_DIR}/libonnxruntime_providers_webgpu.so \
	    ${DESTDIR}${PREFIX}/lib/
.endif

post-install:
	${SH} ${FILESDIR}/install-licenses.sh ${WRKSRC:Q} ${BUILDLINK_DIR:Q} ${DESTDIR}${PREFIX} ${.CURDIR:Q}

# Clang/libc++ on NetBSD needs locale_t / *_l before <locale>.
.if !empty(PKGSRC_COMPILER:Mclang)
CXXFLAGS+=	-D_NETBSD_SOURCE -include locale.h -Wno-error=deprecated-attributes
.endif

.include "../../devel/cmake/build.mk"
.include "../../lang/python/tool.mk"
.include "../../devel/abseil/buildlink3.mk"
BUILDLINK_DEPMETHOD.flatbuffers=	build
BUILDLINK_FILES.microsoft-gsl+=	share/licenses/microsoft-gsl/LICENSE
BUILDLINK_FILES.safeint+=	share/licenses/safeint/LICENSE
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/flatbuffers/buildlink3.mk"
.include "../../devel/flatbuffers/host-flatc.mk"
.include "../../devel/microsoft-gsl/buildlink3.mk"
.include "../../devel/re2/buildlink3.mk"
.include "../../devel/safeint/buildlink3.mk"
.include "../../local-ai/onnx/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../time/howardhinnant-date/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../mk/emberbsd-buildlink-paths.mk"
.include "../../mk/bsd.pkg.mk"
