# $NetBSD: Makefile,v 1.360.2.1 2026/10/25 09:16:50 bsiegert Exp $

DISTNAME=	node-v26.15.1
EXTRACT_SUFX=	.tar.xz

# Explicit replacement host inputs require a separate pkgsrc work directory.
_NODE_SELECTION_PYTHON= ${EMBERBSD_CROSS_BUILD_PYTHON:U${TOOLBASE}/bin/python3.15}
_NODE_HOST_SELECTION= ${NODE_HOST_PROVIDER_PREFIX:U:S,%,%25,g:S,|,%7C,g}|${NODE_HOST_ICU_PREFIX:U:S,%,%25,g:S,|,%7C,g}|${EMBERBSD_NATIVE_CXX_BINDING_RECORD:U:S,%,%25,g:S,|,%7C,g}|ember-host-common-includes${defined(NODE_HOST_RUNTIME_VIEW) && !empty(NODE_HOST_RUNTIME_VIEW):?|${NODE_HOST_RUNTIME_VIEW:S,%,%25,g:S,|,%7C,g}:}
_NODE_HOST_SELECTION_CMD= ${_NODE_SELECTION_PYTHON:Q} -c 'import hashlib,sys; print(hashlib.sha256(sys.argv[1].encode()).hexdigest())' ${_NODE_HOST_SELECTION:Q}
_NODE_HOST_KEY_SUFFIX= ${defined(NODE_HOST_PROVIDER_PREFIX) && defined(NODE_HOST_ICU_PREFIX) || defined(NODE_HOST_RUNTIME_VIEW) && !empty(NODE_HOST_RUNTIME_VIEW):?-${_NODE_HOST_SELECTION:hash}:}
WRKDIR_BASENAME?= work${_CROSSDIR_SUFFIX:U}${_NODE_HOST_KEY_SUFFIX}

.include "../../mk/bsd.prefs.mk"

USE_CXX_FEATURES=	c++20 charconv
USE_LANGUAGES=		c c++
TOOL_DEPENDS+=		bsdtar-[0-9]*:../../archivers/bsdtar
TOOL_DEPENDS+=		v8-source-15.6.75.95nb[1-9]*:../../lang/v8
TOOL_DEPENDS+=		inspector-protocol-[0-9]*:../../devel/inspector-protocol
TOOL_DEPENDS+=		llvm-libc-source>=23.1.4:../../lang/llvm-libc-source
TOOL_DEPENDS+=		clang-python-bindings>=23.1.4:../../lang/clang-python-bindings
TOOL_DEPENDS+=		zlib>=1.3.2nb3:../../devel/zlib
TOOL_DEPENDS+=		${PYPKGPREFIX}-jinja2>=3.1.6:../../textproc/py-jinja2

V8_SOURCE_DIR?=		${TOOLBASE}/share/v8-source
INSPECTOR_PROTOCOL_SOURCE?= ${TOOLBASE}/share/inspector-protocol
LLVM_LIBC_SOURCE?= ${TOOLBASE}/share/llvm-libc-source
ZLIB_SOURCE?= ${TOOLBASE}/share/zlib-source
NODE_COMMON_INCLUDES= ${WRKDIR}/ember-common-includes
# A builtin zlib (EmberBSD base) has no buildlink copy of its header.
NODE_ZLIB_HEADER= ${"${USE_BUILTIN.zlib:Uno:tl}" == "yes":?${_CROSS_DESTDIR:U}${H_ZLIB}:${BUILDLINK_DIR}/include/zlib.h}
NODE_LLVM_LIBC_NAMESPACE= __llvm_libc_cr
CPPFLAGS+= -I${NODE_COMMON_INCLUDES:Q} -I${NODE_COMMON_INCLUDES:Q}/third_party/fp16/src/include -I${NODE_COMMON_INCLUDES:Q}/third_party/llvm-libc/src -DLIBC_NAMESPACE=${NODE_LLVM_LIBC_NAMESPACE}
BUILDLINK_PASSTHRU_DIRS+= ${INSPECTOR_PROTOCOL_SOURCE}
MAKE_ENV+= PYTHONDONTWRITEBYTECODE=1
CONFIGURE_ENV+= PYTHONDONTWRITEBYTECODE=1

CONFIGURE_ARGS+= -Dinspector_protocol_root=${INSPECTOR_PROTOCOL_SOURCE:Q}
CONFIGURE_ARGS+= -Dv8_inspector_protocol_root=${WRKDIR:Q}/v8-inspector-rolled
CONFIGURE_ARGS+= -Dv8_inspector_work_root=${WRKDIR:Q}
CONFIGURE_ARGS+= -Dv8_inspector_sdk_source=${EMBERBSD_SDK_SOURCE:Q}
CONFIGURE_ARGS+= -Dinspector_jinja_root=${TOOLBASE:Q}/${PYSITELIB:Q}
CONFIGURE_ARGS+= -Dember_zlib_source=${ZLIB_SOURCE:Q}
GCC_REQD+=		14

# Optional isolated runtime for new native GYP generators, not build tools.
.if defined(NODE_HOST_RUNTIME_VIEW) && !empty(NODE_HOST_RUNTIME_VIEW)
CONFIGURE_ENV+= EMBERBSD_NODE_HOST_RUNTIME_LAUNCHER=${EMBERBSD_SDK_SOURCE:Q}/scripts/run-darwin-with-runtime.py \
    EMBERBSD_NODE_HOST_RUNTIME_VIEW=${NODE_HOST_RUNTIME_VIEW:Q}
BUILD_DEFS+= NODE_HOST_RUNTIME_VIEW
.endif

# Verify the complete identity as well as the short directory hash.
.if (defined(NODE_HOST_PROVIDER_PREFIX) && !defined(NODE_HOST_ICU_PREFIX)) || (!defined(NODE_HOST_PROVIDER_PREFIX) && defined(NODE_HOST_ICU_PREFIX))
.error Select both NODE_HOST_PROVIDER_PREFIX and NODE_HOST_ICU_PREFIX together
.endif
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
NODE_HOST_PROVIDER_PREFIX?= ${TOOLBASE}
NODE_HOST_ICU_PREFIX?= ${NODE_HOST_PROVIDER_PREFIX}
.endif
.if (defined(NODE_HOST_PROVIDER_PREFIX) && defined(NODE_HOST_ICU_PREFIX)) || (defined(NODE_HOST_RUNTIME_VIEW) && !empty(NODE_HOST_RUNTIME_VIEW))
_NODE_HOST_SELECTION_SHA:= ${_NODE_HOST_SELECTION_CMD:sh}
.if empty(WRKDIR_BASENAME:M*-${_NODE_HOST_SELECTION:hash}) || "${WRKDIR}" != "${BUILD_DIR}/${WRKDIR_BASENAME}"
.error Staged Node host inputs require a keyed pkgsrc work directory
.endif
_NODE_HOST_SELECTION_MARKER= ${WRKDIR}/.node-host-selection
.if exists(${WRKDIR}/.configure_done) && !exists(${_NODE_HOST_SELECTION_MARKER}) && !${_CLEANING}
.error Configured Node work tree lacks host input identity
.endif
.if exists(${_NODE_HOST_SELECTION_MARKER}) && !${_CLEANING}
_NODE_HOST_RECORDED_CMD= ${_NODE_SELECTION_PYTHON:Q} -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).read_text().strip())' ${_NODE_HOST_SELECTION_MARKER:Q}
_NODE_HOST_RECORDED:= ${_NODE_HOST_RECORDED_CMD:sh}
.  if ${_NODE_HOST_RECORDED} != ${_NODE_HOST_SELECTION_SHA}
.error Node host input work directory hash collision
.  endif
.endif
post-configure:
	${ECHO} ${_NODE_HOST_SELECTION_SHA:Q} > ${_NODE_HOST_SELECTION_MARKER:Q}
.endif

.if ${OPSYS} == "Darwin" && ${USE_CROSS_COMPILE:Uno:tl} != "yes"
post-patch: node-darwin-runtime-config
.PHONY: node-darwin-runtime-config
node-darwin-runtime-config:
	${PATCH} ${PATCH_FUZZ_FACTOR} ${PATCH_ARGS} < ${FILESDIR:Q}/darwin-runtime-config.patch
.endif

# patch(1) can leave .orig backups in the npm tree, and npm installs that
# tree as it is. Remove them so that the PLIST check sees only npm files.
post-patch: node-remove-npm-patch-backups
.PHONY: node-remove-npm-patch-backups
node-remove-npm-patch-backups:
	${FIND} ${WRKSRC:Q}/deps/npm -type f -name '*.orig' -exec ${RM} -f {} +

# Metagen uses an executable host Clang in native and cross builds.
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
_NODE_METAGEN_COMPILER_PREFIX?= ${TOOLBASE}
.else
_NODE_METAGEN_COMPILER_PREFIX?= ${CLANGBASE:U${TOOLBASE}}
.endif
_NODE_METAGEN_CLANG?= ${_NODE_METAGEN_COMPILER_PREFIX}/bin/clang++
_NODE_METAGEN_RESOURCE_CMD= ${_NODE_METAGEN_CLANG:Q} -print-resource-dir
_NODE_METAGEN_RESOURCE= ${_NODE_METAGEN_RESOURCE_CMD:sh}
.if ${NATIVE_OPSYS} == "Darwin"
# Compiling generated V8 code exceeds Darwin's default compiler stack.
UNLIMIT_RESOURCES+=	stacksize
_NODE_METAGEN_LIBCLANG?= ${_NODE_METAGEN_COMPILER_PREFIX}/lib/libclang.dylib
.else
_NODE_METAGEN_LIBCLANG?= ${_NODE_METAGEN_COMPILER_PREFIX}/lib/libclang.so
.endif
CONFIGURE_ARGS+= -Dember_v8_cxx_wrapper=${TOOLBASE:Q}/libexec/cwrappers/c++-wrapper
CONFIGURE_ARGS+= -Dember_v8_selected_clang=${_NODE_METAGEN_CLANG:Q}
CONFIGURE_ARGS+= -Dember_v8_libclang=${_NODE_METAGEN_LIBCLANG:Q}
CONFIGURE_ARGS+= -Dember_v8_python_bindings=${TOOLBASE:Q}/share/clang-python-bindings
CONFIGURE_ARGS+= -Dember_v8_clang_resource=${_NODE_METAGEN_RESOURCE:Q}
.if !empty(EMBERBSD_NATIVE_CXX_BINDING_RECORD:U)
CONFIGURE_ARGS+= -Dember_v8_host_binding_record=${EMBERBSD_NATIVE_CXX_BINDING_RECORD:Q}
.  if ${USE_CROSS_COMPILE:Uno:tl} != "yes"
CONFIGURE_ARGS+= -Dember_v8_target_binding_record=${EMBERBSD_NATIVE_CXX_BINDING_RECORD:Q}
.  endif
.endif
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
NODE_HOST_INCLUDES= ${WRKDIR}/ember-host-common-includes
BUILD_DEFS+= NODE_HOST_PROVIDER_PREFIX NODE_HOST_ICU_PREFIX
.if ${NATIVE_OPSYS} == "Darwin"
_NODE_HOST_OS= mac
.elif ${NATIVE_OPSYS} == "Linux"
_NODE_HOST_OS= linux
.elif ${NATIVE_OPSYS} == "NetBSD"
_NODE_HOST_OS= netbsd
.else
PKG_FAIL_REASON+= "Node cross host OS ${NATIVE_OPSYS} is not supported"
.endif
CONFIGURE_ARGS+= -Dhost_os=${_NODE_HOST_OS}
CONFIGURE_ENV+= EMBERBSD_NODE_TARGET_SYSROOT=${EMBERBSD_CROSS_SYSROOT:Q}
CXXFLAGS+= -fmacro-prefix-map=${INSPECTOR_PROTOCOL_SOURCE:Q}=deps/inspector_protocol
CONFIGURE_ENV+= EMBERBSD_NODE_HOST_ICU_PREFIX=${NODE_HOST_ICU_PREFIX:Q} \
    EMBERBSD_NODE_HOST_PREFIX=${NODE_HOST_PROVIDER_PREFIX:Q} \
    EMBERBSD_NODE_HOST_ALIASES=${NODE_HOST_INCLUDES:Q} \
    EMBERBSD_NODE_LLVM_LIBC_NAMESPACE=${NODE_LLVM_LIBC_NAMESPACE:Q} \
    EMBERBSD_NODE_HOST_PKGCONF=${TOOLBASE:Q}/bin/pkgconf
CONFIGURE_ARGS+= -Dember_v8_host_driver_mode=direct
CONFIGURE_ARGS+= -Dember_v8_target_binding_record=${EMBERBSD_CROSS_TOOLS:Q}/commands/commands.json
CONFIGURE_ENV+= CC_host=${NATIVE_CC:Q} CXX_host=${NATIVE_CXX:Q} AR_host=${NATIVE_AR:Q}
MAKE_ENV+= CC_host=${NATIVE_CC:Q} CXX_host=${NATIVE_CXX:Q} AR_host=${NATIVE_AR:Q}
.endif

# Native GYP links are heavy in both build and install (install depends on all).
# Use the selected native C++ wrapper and the shared SDK link launcher for both.
.if ${OPSYS} == "Darwin" && ${EMBERBSD_DARWIN_BOOTSTRAP:Uno:tl} == "yes"
.  if !empty(EMBERBSD_DARWIN_LINKER_LAUNCHER:U)
_NODE_DARWIN_LAUNCHER= ${EMBERBSD_DARWIN_LINKER_LAUNCHER}
.  elif !empty(EMBERBSD_GCC16_LINKER_LAUNCHER:U)
_NODE_DARWIN_LAUNCHER= ${EMBERBSD_GCC16_LINKER_LAUNCHER}
.  elif !empty(EMBERBSD_DARWIN_CMAKE_LINKER_LAUNCHER:U)
_NODE_DARWIN_MISSING_LINKER= yes
.  endif
.  if defined(_NODE_DARWIN_LAUNCHER)
_NODE_DARWIN_LINK= ${_NODE_DARWIN_LAUNCHER} ${WRAPPER_BINDIR:Q}/${CXX:T:Q}
MAKE_FLAGS+= LINK.target=${_NODE_DARWIN_LINK:Q} LINK.host=${_NODE_DARWIN_LINK:Q}
.  endif
.  if defined(_NODE_DARWIN_MISSING_LINKER)
.PHONY: node-check-link-launcher
pre-build: node-check-link-launcher
pre-install: node-check-link-launcher
node-check-link-launcher:
	${FAIL_MSG} "Node requires the SDK shell link launcher; update the native configuration."
.  endif
.endif

# Darwin uses a platform archive tool, not GNU libtool.
.if ${OPSYS} == "Darwin" && defined(EMBERBSD_DARWIN_LIBTOOL)
MAKE_ENV+=	GYP_LIBTOOL=${EMBERBSD_DARWIN_LIBTOOL:Q}
.endif

.if ${OPSYS} == "Darwin" && defined(MACOSX_DEPLOYMENT_TARGET)
CONFIGURE_ARGS+=	-Dmac_deployment_target=${MACOSX_DEPLOYMENT_TARGET:Q}
.endif

# Selected host ABI metadata is data, not a compiler/tool search path.
.if ${OPSYS} == "Darwin" && \
    (${EMBERBSD_DARWIN_BOOTSTRAP:Uno:tl} == "yes" || \
    defined(NODE_GYP_XCODE_VERSION_PLIST) || defined(EMBERBSD_DARWIN_XCODE_VERSION_PLIST))
NODE_GYP_XCODE_VERSION_PLIST?= ${EMBERBSD_DARWIN_XCODE_VERSION_PLIST:U}
_NODE_GYP_METADATA_ENV= GYP_MACOS_SDK_PATH=${OSX_SDK_PATH:Q} \
	GYP_XCODE_VERSION_PLIST=${NODE_GYP_XCODE_VERSION_PLIST:Q}
CONFIGURE_ENV+=	${_NODE_GYP_METADATA_ENV}
MAKE_ENV+=	${_NODE_GYP_METADATA_ENV}
.endif

# XXX: figure out a way to add rpaths to torque
MAKE_ENV+=	LD_LIBRARY_PATH=${PREFIX}/lib

# Use the common Undici provider for the built-in fetch implementation.
DEPENDS+=	undici>=8.12.4:../../www/undici
.if ${OPSYS} == "Darwin"
BUILD_DEPENDS+=	llhttp-wasi>=9.4.4:../../www/llhttp-wasi
CONFIGURE_ARGS+=	--shared-builtin-undici/undici-path=../lib/node_modules/undici/loader.js
.PHONY: node-undici-build-view
pre-build: node-undici-build-view
node-undici-build-view:
	${_NODE_SELECTION_PYTHON:Q} -B ${FILESDIR:Q}/node-undici-build-view.py \
	    --pkg-info ${TOOLBASE:Q}/sbin/pkg_info --pkgdb ${PKG_DBDIR:Q} \
	    --prefix ${PKG_DBDIR:H:Q} --runtime-prefix ${PREFIX:Q} \
	    --recipe ${PKGSRCDIR:Q}/www/undici --out ${WRKSRC:Q}/out \
	    --python ${_NODE_SELECTION_PYTHON:Q}
.else
CONFIGURE_ARGS+=	--shared-builtin-undici/undici-path=${PREFIX:Q}/lib/node_modules/undici/loader.js
.endif

CONFIGURE_ARGS+=	--shared-abseil
CONFIGURE_ARGS+=	--shared-temporal_capi
CONFIGURE_ARGS+=	--shared-zstd
CONFIGURE_ARGS+=	--shared-uvwasi
CONFIGURE_ARGS+=	--shared-simdjson
CONFIGURE_ARGS+=	--shared-http-parser
CONFIGURE_ARGS+=	--shared-ada
CONFIGURE_ARGS+=	--shared-merve
CONFIGURE_ARGS+=	--shared-nbytes
CONFIGURE_ARGS+=	--shared-simdutf
CONFIGURE_ARGS+=	--shared-highway
CONFIGURE_ARGS+=	--shared-hdr-histogram
CONFIGURE_ARGS+=	--shared-lief
CONFIGURE_ARGS+=	--shared-ffi
CONFIGURE_ARGS+=	--shared-gtest
CONFIGURE_ARGS+=	--shared-nghttp3
CONFIGURE_ARGS+=	--shared-ngtcp2

# The SDK target must select GYP's target flavor independently of the host.
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD"
.  if ${EMBERBSD_CROSS_TARGET:U} == "amd64"
CONFIGURE_ARGS+= --dest-os=netbsd --dest-cpu=x64 --cross-compiling
.  elif ${EMBERBSD_CROSS_TARGET:U} == "aarch64"
CONFIGURE_ARGS+= --dest-os=netbsd --dest-cpu=arm64 --cross-compiling
.  endif
.endif

CHECK_INTERPRETER_SKIP+=	lib/node_modules/corepack/shims/*.ps1
CHECK_PORTABILITY_SKIP+=	deps/uv/autogen.sh
# The build does not use this V8 profiling script; the Node 26 update dropped
# the pkgsrc patch that made its test portable.
CHECK_PORTABILITY_SKIP+=	deps/v8/tools/profiling/run-llprof.sh
CHECK_PORTABILITY_SKIP+=	deps/v8/tools/cppgc/export_to_github.sh
CHECK_PORTABILITY_SKIP+=	deps/v8/tools/cppgc/test_cmake.sh
CHECK_PORTABILITY_SKIP+=	tools/macos-installer/pkgbuild/npm/scripts/preinstall

.if ${MACHINE_ARCH} == "i386"
# required for SSE2 code under i386.
CXXFLAGS+=	-mstackrealign
.endif

.include "options.mk"

# Node turns on -latomic for arm, mips and ppc.
.if ${MACHINE_ARCH:M*arm*} || \
    ${MACHINE_ARCH:M*powerpc*} || \
    ${MACHINE_ARCH:M*mips*}
.include "../../devel/libatomic/buildlink3.mk"
.endif

# Match the security fixes in the selected release.
BUILDLINK_API_DEPENDS.brotli+=	brotli>=1.2.1
BUILDLINK_API_DEPENDS.libcares+=	libcares>=1.34.9

# Use only the common V8 source provider. Preserve the bundled archive tree
# outside the active Node source path for recovery and provenance.
post-extract:
	${TEST} ! -e ${WRKDIR:Q}/node-upstream-v8-original || { ${ECHO_MSG} "Preserved Node V8 source already exists"; exit 1; }
	${TEST} -f ${V8_SOURCE_DIR:Q}/emberbsd-prepared-source.json || { ${ECHO_MSG} "Common V8 source receipt missing"; exit 1; }
	${TEST} ! -e ${WRKDIR:Q}/node-upstream-inspector-original || { ${ECHO_MSG} "Preserved inspector source already exists"; exit 1; }
	${MV} ${WRKSRC:Q}/deps/inspector_protocol ${WRKDIR:Q}/node-upstream-inspector-original
	${MV} ${WRKSRC:Q}/deps/v8 ${WRKDIR:Q}/node-upstream-v8-original
	${MKDIR} ${WRKSRC:Q}/deps/v8
	${MKDIR} ${NODE_COMMON_INCLUDES:Q}/third_party/llvm-libc ${NODE_COMMON_INCLUDES:Q}/third_party/googletest/src/googletest/include
	${MKDIR} ${NODE_COMMON_INCLUDES:Q}/third_party/fp16/src
	${MKDIR} ${NODE_COMMON_INCLUDES:Q}/third_party/dragonbox/src
	${MKDIR} ${NODE_COMMON_INCLUDES:Q}/third_party/fast_float/src
	${LN} -s ${BUILDLINK_DIR:Q}/include/dragonbox-1.1.3 ${NODE_COMMON_INCLUDES:Q}/third_party/dragonbox/src/include
	${LN} -s ${BUILDLINK_DIR:Q}/include ${NODE_COMMON_INCLUDES:Q}/third_party/fast_float/src/include
	${LN} -s ${BUILDLINK_DIR:Q}/include/dragonbox-1.1.3/dragonbox ${NODE_COMMON_INCLUDES:Q}/dragonbox
	${LN} -s ${BUILDLINK_DIR:Q}/include/fast_float ${NODE_COMMON_INCLUDES:Q}/fast_float
	${LN} -s ${BUILDLINK_DIR:Q}/include ${NODE_COMMON_INCLUDES:Q}/third_party/fp16/src/include
	${MKDIR} ${NODE_COMMON_INCLUDES:Q}/third_party/zlib
	${LN} -s ${NODE_ZLIB_HEADER:Q} ${NODE_COMMON_INCLUDES:Q}/third_party/zlib/zlib.h
	${LN} -s ${ZLIB_SOURCE:Q}/google ${NODE_COMMON_INCLUDES:Q}/third_party/zlib/google
	${LN} -s ${LLVM_LIBC_SOURCE:Q} ${NODE_COMMON_INCLUDES:Q}/third_party/llvm-libc/src
	${LN} -s ${BUILDLINK_DIR:Q}/include/gtest ${NODE_COMMON_INCLUDES:Q}/third_party/googletest/src/googletest/include/gtest
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
	${MKDIR} ${NODE_HOST_INCLUDES:Q}/third_party/llvm-libc ${NODE_HOST_INCLUDES:Q}/third_party/googletest/src/googletest/include
	${MKDIR} ${NODE_HOST_INCLUDES:Q}/third_party/fp16/src ${NODE_HOST_INCLUDES:Q}/third_party/dragonbox/src ${NODE_HOST_INCLUDES:Q}/third_party/fast_float/src ${NODE_HOST_INCLUDES:Q}/third_party/zlib
	${LN} -s ${NODE_HOST_PROVIDER_PREFIX:Q}/include/dragonbox-1.1.3 ${NODE_HOST_INCLUDES:Q}/third_party/dragonbox/src/include
	${LN} -s ${NODE_HOST_PROVIDER_PREFIX:Q}/include ${NODE_HOST_INCLUDES:Q}/third_party/fast_float/src/include
	${LN} -s ${NODE_HOST_PROVIDER_PREFIX:Q}/include/dragonbox-1.1.3/dragonbox ${NODE_HOST_INCLUDES:Q}/dragonbox
	${LN} -s ${NODE_HOST_PROVIDER_PREFIX:Q}/include/fast_float ${NODE_HOST_INCLUDES:Q}/fast_float
	${LN} -s ${NODE_HOST_PROVIDER_PREFIX:Q}/include ${NODE_HOST_INCLUDES:Q}/third_party/fp16/src/include
	${LN} -s ${NODE_HOST_PROVIDER_PREFIX:Q}/include/zlib.h ${NODE_HOST_INCLUDES:Q}/third_party/zlib/zlib.h
	${LN} -s ${ZLIB_SOURCE:Q}/google ${NODE_HOST_INCLUDES:Q}/third_party/zlib/google
	${LN} -s ${LLVM_LIBC_SOURCE:Q} ${NODE_HOST_INCLUDES:Q}/third_party/llvm-libc/src
	${LN} -s ${NODE_HOST_PROVIDER_PREFIX:Q}/include/gtest ${NODE_HOST_INCLUDES:Q}/third_party/googletest/src/googletest/include/gtest
.endif
	${TOOLBASE:Q}/bin/bsdtar -cf ${WRKDIR:Q}/node-common-v8.tar -C ${V8_SOURCE_DIR:Q} .
	${TOOLBASE:Q}/bin/bsdtar -xf ${WRKDIR:Q}/node-common-v8.tar -C ${WRKSRC:Q}/deps/v8
	${RM} ${WRKDIR:Q}/node-common-v8.tar
	${TOOL_PYTHONBIN:Q} -B ${WRKSRC:Q}/deps/v8/third_party/inspector_protocol/roll.py \
	    --build-source ${INSPECTOR_PROTOCOL_SOURCE:Q} --build-root ${WRKDIR:Q} \
	    --build-output ${WRKDIR:Q}/v8-inspector-rolled \
	    --build-receipt ${INSPECTOR_PROTOCOL_SOURCE:Q}/emberbsd-prepared-source.json \
	    --build-sdk-source ${EMBERBSD_SDK_SOURCE:Q}

REPLACE_TOOL_PYTHON+= configure tools/gyp/pylib/gyp/flock_tool.py
.include "../../lang/nodejs/Makefile.common"
REPLACE_PYTHON:= ${REPLACE_PYTHON:Nconfigure:Ntools/gyp/pylib/gyp/flock_tool.py}
CONFIG_SHELL= ${TOOL_PYTHONBIN}

.include "../../archivers/zstd/buildlink3.mk"
.include "../../devel/abseil/buildlink3.mk"
.include "../../devel/googletest/buildlink3.mk"
.include "../../devel/fp16/buildlink3.mk"
.include "../../devel/temporal-capi/buildlink3.mk"
.include "../../devel/uvwasi/buildlink3.mk"
.include "../../devel/simdjson/buildlink3.mk"
.include "../../www/llhttp/buildlink3.mk"
.include "../../devel/ada-url/buildlink3.mk"
.include "../../devel/ada-idna/buildlink3.mk"
.include "../../devel/merve/buildlink3.mk"
.include "../../devel/nbytes/buildlink3.mk"
.include "../../devel/simdutf/buildlink3.mk"
.include "../../math/dragonbox/buildlink3.mk"
.include "../../math/fast_float/buildlink3.mk"
.include "../../graphics/libhighway/buildlink3.mk"
.include "../../devel/hdr-histogram/buildlink3.mk"
.include "../../devel/lief/buildlink3.mk"
.include "../../devel/libffi/buildlink3.mk"
.include "../../net/ngtcp2/buildlink3.mk"
.include "../../www/nghttp3/buildlink3.mk"
.include "../../mk/atomic64.mk"
.include "../../mk/bsd.pkg.mk"
