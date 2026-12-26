# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted). Build the LiteRT CPU runtime.
.include "../../devel/litert/version.mk"

DISTNAME=	litert-runtime-${LITERT_VERSION}
DISTFILES=	# The source package owns the upstream archive.
CATEGORIES=	local-ai
MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/google-ai-edge/LiteRT/
COMMENT=	LiteRT CPU inference runtime and public API
LICENSE=	apache-2.0

BUILD_DEPENDS+=	litert-source-${LITERT_VERSION}{,nb*}:../../devel/litert

WRKSRC=		${WRKDIR}/litert
USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++20
USE_TOOLS+=	pax sed find sort mktemp cmp basename
BUILD_TARGET=	litert_cpu_package

.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "NetBSD" && !empty(MACHINE_ARCH:Maarch64*)
PKGREVISION=	1
CMAKE_CONFIGURE_ARGS+=	-DEMBER_LITERT_CPU_ARCHIVES=ON
.endif
_SRC=	${BUILDLINK_DIR}/share
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-Dcpuinfo_DIR=${BUILDLINK_DIR}/share/cpuinfo
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POSITION_INDEPENDENT_CODE=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_CXX_STANDARD=20
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_FULLY_DISCONNECTED=ON
CMAKE_CONFIGURE_ARGS+=	-DFLATC_BIN=${FLATC_FOR_BUILD}
CMAKE_CONFIGURE_ARGS+=	-DTFLITE_HOST_TOOLS_DIR=${FLATC_FOR_BUILD:H}
CMAKE_CONFIGURE_ARGS+=	-DTFLITE_ENABLE_GPU=OFF -DTFLITE_ENABLE_XNNPACK=OFF
CMAKE_CONFIGURE_ARGS+=	-DTFLITE_ENABLE_NNAPI=OFF -DTFLITE_ENABLE_INSTALL=OFF
CMAKE_CONFIGURE_ARGS+=	-DLITERT_ENABLE_GPU=OFF -DLITERT_ENABLE_NPU=OFF
CMAKE_CONFIGURE_ARGS+=	-DLITERT_BUILD_TESTS=OFF -DLITERT_BUILD_TENSOR=OFF
CMAKE_CONFIGURE_ARGS+=	-DLITERT_DISABLE_KLEIDIAI=ON -DRUY_MINIMAL_BUILD=ON
CMAKE_CONFIGURE_ARGS+=	-DLITERT_SAFEINT_INCLUDE_DIR=${BUILDLINK_DIR}/include
CMAKE_CONFIGURE_ARGS+=	-DLITERT_MLDRIFT_SOURCE_DIR=${_SRC}/ml-drift-source
CMAKE_CONFIGURE_ARGS+=	-DTENSORFLOW_HEADERS_INCLUDE_DIR=${_SRC}/tensorflow-headers
CMAKE_CONFIGURE_ARGS+=	-DML_DTYPES_SOURCE_DIR=${_SRC}/ml-dtypes-source
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_SOURCE_DIR_ML_DTYPES=${_SRC}/ml-dtypes-source
.for dep in farmhash fft2d gemmlowp ruy
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_SOURCE_DIR_${dep:tu}=${_SRC}/${dep}-source
.endfor

do-extract:
	${MKDIR} ${WRKSRC}
	cd ${CROSS_DESTDIR:U}${PREFIX}/share/litert-source && ${PAX} -rw -pp \
	    -s '|.*/testdata/.*$$||' -s '|.*/prebuilt/.*$$||' \
	    litert tflite third_party tensorflow weight_loader LICENSE ${WRKSRC}
	${CP} ${FILESDIR}/CMakeLists.txt ${FILESDIR}/EmberLiteRtConfig.cmake ${WRKSRC}/

pre-configure:
	${SH} ${FILESDIR}/regenerate-schemas.sh ${FLATC_FOR_BUILD:Q} ${WRKSRC:Q}

do-install:
	${SETENV} DESTDIR=${DESTDIR:Q} ${CMAKE} --install ${WRKSRC}/${CMAKE_BUILD_DIR} --component LiteRtCPU

GENERATE_PLIST+=	cd ${DESTDIR}${PREFIX}; ${FIND} lib include share -type f -print | ${SORT};

BUILDLINK_DEPMETHOD.flatbuffers?=	build
BUILDLINK_DEPMETHOD.fp16?=	build
BUILDLINK_DEPMETHOD.safeint?=	build
BUILDLINK_DEPMETHOD.eigen3?=	build
.if ${OPSYS} == "NetBSD" && (!empty(MACHINE_ARCH:Maarch64*) || !empty(MACHINE_ARCH:M*arm*))
# The portable Ruy backend does not call the topology library.
BUILDLINK_DEPMETHOD.cpuinfo?=	build
.endif
.include "../../devel/abseil/buildlink3.mk"
.include "../../devel/flatbuffers/buildlink3.mk"
.include "../../devel/flatbuffers/host-flatc.mk"
.include "../../devel/fp16/buildlink3.mk"
.include "../../devel/farmhash/buildlink3.mk"
.include "../../devel/fft2d/buildlink3.mk"
.include "../../devel/gemmlowp/buildlink3.mk"
.include "../../devel/ml-dtypes/buildlink3.mk"
.include "../../devel/ml-drift-source/buildlink3.mk"
.include "../../devel/ruy/buildlink3.mk"
.include "../../devel/tensorflow-headers/buildlink3.mk"
.include "../../devel/safeint/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../sysutils/cpuinfo/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
