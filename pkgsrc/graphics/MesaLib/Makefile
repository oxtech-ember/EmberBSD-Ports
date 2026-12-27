# $NetBSD: Makefile,v 1.220 2026/04/06 10:47:10 wiz Exp $
# Origin: EmberBSD; AI-assisted bounded NetBSD 11/AArch64 and amd64 candidate.
.include "mesa-source.mk"
PKGNAME=	${DISTNAME:S/mesa/MesaLib/}
PKGREVISION=	8
CATEGORIES=	graphics
MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.mesa3d.org/
COMMENT=	OpenGL and Vulkan with RadeonSI, NVK, V3D, PowerVR, VirGL, Zink and software rendering
LICENSE=	mit
CONFLICTS+=	libglapi-[0-9]* libglvnd-[0-9]*
ONLY_FOR_PLATFORM=	NetBSD-11.*-aarch64 NetBSD-11.*-x86_64
USE_TOOLS+=	bison flex pkg-config xgettext
USE_TOOLS+=	cmp
USE_LANGUAGES=	c c++
USE_CC_FEATURES+=	c11
USE_CXX_FEATURES+=	c++17
MESON_REQD+=	1.12.1
PYTHON_FOR_BUILD_ONLY=	tool
PYTHON_VERSION_REQD=	315
.include "../../mk/bsd.prefs.mk"
# AArch64 only: the PowerVR BO cache holds 16 MiB and 128 buffers.
.if ${MACHINE_ARCH} == "aarch64"
PKGREVISION=	9
.endif
# Do not wait for the semaphores of a lost device.
USE_TOOLS+=	patch
post-patch: mesa-device-lost-wait
.PHONY: mesa-device-lost-wait
mesa-device-lost-wait:
	cd ${WRKSRC} && ${PATCH} -p0 -F0 <${FILESDIR}/device-lost-wait.diff
.include "../../lang/python/pyversion.mk"
.include "features.mk"
.include "options.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && empty(PKG_OPTIONS:Msoftpipe-only)
.include "cross-llvm.mk"
.endif
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Mesa lexers handle yywrap themselves. Flex only generates source on the host.
TOOL_DEPENDS+=	flex>=2.5.4a:../../devel/flex
TOOLS_PLATFORM.flex=	${TOOLBASE}/bin/flex
.endif
TOOL_DEPENDS+=	${PYPKGPREFIX}-mako>=1.4.3:../../devel/py-mako
TOOL_DEPENDS+=	${PYPKGPREFIX}-packaging-[0-9]*:../../devel/py-packaging
TOOL_DEPENDS+=	${PYPKGPREFIX}-yaml>=6.0.3nb1:../../textproc/py-yaml
SUBST_CLASSES+=	python
SUBST_STAGE.python=	pre-configure
SUBST_FILES.python=	meson.build
SUBST_SED.python=	-e 's|@PYTHONBIN@|${TOOL_PYTHONBIN}|g'
PLIST_VARS+= intel v3d powervr radeonsi radv nvk full_drivers vaapi
.if !empty(PKG_OPTIONS:Msoftpipe-only)
# X11 software renderer retains common GL, EGL, GLES and GBM interfaces.
MESON_ARGS+= -Dgallium-drivers=softpipe
MESON_ARGS+= -Dplatforms=x11 -Dglx=dri -Dllvm=disabled
.if !empty(PKG_OPTIONS:Mpowervr)
# This small set uses sealed host generators and does not link target LLVM.
.if ${USE_CROSS_COMPILE:Uno:tl} != "yes"
PKG_FAIL_REASON+= "The powervr option requires a cross build with sealed Mesa generators"
.else
_EMBERBSD_MESA_GENERATOR_PROFILES+= powervr
.endif
MESON_ARGS+= -Dvulkan-drivers=imagination -Dimagination-srv=false
MESON_ARGS+= -Dimagination-uscgen-devices= -Dvulkan-manifest-per-architecture=false
DEPENDS+= vulkan-loader>=1.4.357.0:../../graphics/vulkan-loader
PLIST.powervr= yes
.else
MESON_ARGS+= -Dvulkan-drivers=
# Mesa 26.3 uses auto, not disabled, for these optional compiler choices.
MESON_ARGS+= -Dmesa-clc=auto -Dprecomp-compiler=auto -Dspirv-tools=disabled
.endif
.else
PLIST.full_drivers= yes
# Zink loads the common Vulkan loader at runtime. An ICD stays optional.
DEPENDS+= vulkan-loader>=1.4.357.0:../../graphics/vulkan-loader
.if ${MACHINE_ARCH} == "x86_64"
MESON_ARGS+=	-Dgallium-drivers=iris,radeonsi,virgl,softpipe,llvmpipe,zink
# RADV ICD for amdgpu (Dawn/WebGPU and Zink on Nick).  A native build adds
# NVK for nouveau (see nvk.mk).
MESON_ARGS+=	-Dvulkan-manifest-per-architecture=false
.  if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
MESON_ARGS+=	-Dvulkan-drivers=amd
.  else
MESON_ARGS+=	-Dvulkan-drivers=amd,nouveau
.include "nvk.mk"
.  endif
PLIST.intel=	yes
PLIST.radeonsi=	yes
PLIST.radv=	yes
# RADV compiles its BVH shaders with glslangValidator on the build host.
TOOL_DEPENDS+=	glslang>=16.6.0:../../graphics/glslang
_EMBERBSD_MESA_GENERATOR_PROFILES+= intel
_EMBERBSD_MESA_LLVM_TRIPLE=	x86_64-unknown-netbsd
BUILDLINK_API_DEPENDS.libdrm+=	libdrm>=2.4.134nb7
.else
MESON_ARGS+=	-Dgallium-drivers=v3d,virgl,softpipe,llvmpipe,zink
# One AArch64 package serves all boards. It contains the PowerVR and V3D ICDs.
MESON_ARGS+=	-Dvulkan-drivers=imagination,broadcom -Dimagination-srv=false
MESON_ARGS+=	-Dimagination-uscgen-devices= -Dvulkan-manifest-per-architecture=false
PLIST.v3d=	yes
PLIST.powervr=	yes
_EMBERBSD_MESA_GENERATOR_PROFILES+= powervr
_EMBERBSD_MESA_LLVM_TRIPLE=	aarch64-unknown-netbsd
.endif
MESON_ARGS+= -Dplatforms=x11,wayland -Dglx=dri
MESON_ARGS+= -Dllvm=enabled -Dshared-llvm=enabled -Dllvm-orcjit=true
.endif
MESON_ARGS+= -Degl=enabled -Dgbm=enabled -Dglvnd=disabled
MESON_ARGS+= -Dgles1=enabled -Dgles2=enabled -Dopengl=true
MESON_ARGS+= -Dvulkan-layers= -Dtools=
.if !empty(_EMBERBSD_MESA_GENERATOR_PROFILES)
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Cross builds run the matching sealed generators on the build host.
MESON_ARGS+= -Dmesa-clc=system -Dprecomp-compiler=system
MESON_ARGS+= -Dspirv-tools=disabled
_EMBERBSD_MESA_GENERATOR_NAMES= mesa_clc vtn_bindgen2
.if !empty(_EMBERBSD_MESA_GENERATOR_PROFILES:Mpowervr)
_EMBERBSD_MESA_GENERATOR_NAMES+= pco_clc pdsc_precomp
.endif
.include "mesa-generators.mk"
.else
# Native builds compile and run the upstream generators with the selected GCC.
# These libraries serve build-only tools. Mesa keeps its LLVM runtime link.
MESON_ARGS+= -Dmesa-clc=enabled -Dprecomp-compiler=enabled
MESON_ARGS+= -Dspirv-tools=enabled
MESON_ARGS+= -Dinstall-mesa-clc=false -Dinstall-precomp-compiler=false
BUILDLINK_DEPMETHOD.clang=	build
.include "../../lang/clang/buildlink3.mk"
BUILDLINK_DEPMETHOD.spirv-tools=	build
BUILDLINK_API_DEPENDS.spirv-tools+= spirv-tools>=2026.4nb1
.include "../../parallel/spirv-tools/buildlink3.mk"
# LLVM 23.1 requires Translator from the same major.minor release family.
BUILDLINK_API_DEPENDS.spirv-llvm-translator+= spirv-llvm-translator>=23.1.2<23.2
BUILDLINK_DEPMETHOD.spirv-llvm-translator=	build
.include "../../parallel/spirv-llvm-translator/buildlink3.mk"
.endif
.endif
# VA support is shared by the selected RadeonSI and VirGL drivers.
# Mesa uses libva headers to build the dynamically loaded backend.
.if empty(PKG_OPTIONS:Msoftpipe-only)
BUILDLINK_DEPMETHOD.libva?= build
.include "../../multimedia/libva/buildlink3.mk"
MESON_ARGS+= -Dgallium-va=enabled
_MESA_VIDEO_CODECS= all_free,h264dec,h265dec
.if ${MACHINE_ARCH} == "x86_64" && ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Enable H.264 recording in the amd64 target package.
_MESA_VIDEO_CODECS:= ${_MESA_VIDEO_CODECS},h264enc
PKGREVISION=	9
.endif
MESON_ARGS+= -Dvideo-codecs=${_MESA_VIDEO_CODECS}
PLIST.vaapi= yes
.else
MESON_ARGS+= -Dgallium-va=disabled
.endif
MESON_ARGS+= -Dgallium-mediafoundation=disabled
MESON_ARGS+=	-Dgallium-rusticl=false -Dteflon=false -Dperfetto=false
MESON_ARGS+=	-Dmicrosoft-clc=disabled -Dallow-fallback-for=
MESON_ARGS+=	-Dzlib=enabled -Dzstd=enabled -Ddisplay-info=disabled
MESON_ARGS+=	-Dlibunwind=disabled -Dvalgrind=disabled
# Tests are opt-in so normal package builds do not compile the test suite.
MESON_ARGS+=	-Db_lto=false
.if !empty(PKG_OPTIONS:Mtests)
MESON_ARGS+=	-Dbuild-tests=true
BUILDLINK_API_DEPENDS.googletest+= googletest>=1.18.0
BUILDLINK_DEPMETHOD.googletest= build
.include "../../devel/googletest/buildlink3.mk"
.else
MESON_ARGS+=	-Dbuild-tests=false
.endif
.if empty(PKG_OPTIONS:Mtests)
pre-test:
	@${ERROR_MSG} "Mesa upstream tests require PKG_OPTIONS.MesaLib+=tests"
	${FALSE}
.endif
PKGCONFIG_OVERRIDE_STAGE=	pre-install
.for pc in gl glx egl gbm glesv1_cm glesv2 dri
PKGCONFIG_OVERRIDE+=	output/meson-private/${pc}.pc
.endfor
.if empty(PKG_OPTIONS:Msoftpipe-only)
.include "../../lang/llvm/buildlink3.mk"
.endif
.if ${USE_CROSS_COMPILE:tl} == "yes"
USE_TOOLS+=	digest
# The accepted metadata tool records the real installed sysroot path.
_EMBERBSD_LLVM_SYSROOT!= cd ${CROSS_DESTDIR:Q} && pwd -P
BUILDLINK_TRANSFORM+= I:${_EMBERBSD_LLVM_SYSROOT}${PREFIX}:${BUILDLINK_DIR}
# This host executable must understand the target ELF format for ABI checks.
MESON_BINARIES+=	nm
MESON_BINARY.nm=	${TOOLDIR}/bin/${MACHINE_GNU_PLATFORM}-nm
.if !empty(PKG_OPTIONS:Mwayland)
.include "../../devel/wayland-protocols/cross-scanner.mk"
.endif
.endif
.if empty(PKG_OPTIONS:Msoftpipe-only)
# The explicit absolute binary prevents Meson's default tool/CMake search.
MESON_BINARIES+=	llvm-config
MESON_BINARY.llvm-config=	${LLVM_CONFIG_PATH}
.endif
# Native and cross packages must pass the same staged ELF compatibility gate.
# The actual SDK API check runs in pre-configure before its first use.
_EMBERBSD_MESA_ELF_CHECK= ${TOOL_PYTHONBIN:Q} -B -E -S ${FILESDIR:Q}/check-dynamic-elf.py \
	--sdk-source ${EMBERBSD_SDK_SOURCE:U:Q} --arch ${MACHINE_ARCH:Q}
_EMBERBSD_MESA_STAGED_LIB= ${DESTDIR}${PREFIX}/lib
.if ${MACHINE_ARCH} == "x86_64" && empty(PKG_OPTIONS:Msoftpipe-only)
# RadeonSI requires libelf. Qualify the OS base provider before Meson probes it.
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
_EMBERBSD_MESA_LIBELF_MODE=	cross
_EMBERBSD_MESA_LIBELF_ROOT=	${CROSS_DESTDIR:U}
.if empty(CROSS_DESTDIR:M/*)
PKG_FAIL_REASON+= "Cross Mesa requires an absolute CROSS_DESTDIR for base libelf"
.endif
.else
_EMBERBSD_MESA_LIBELF_MODE=	native
_EMBERBSD_MESA_LIBELF_ROOT=	/
.endif
# The check compares the base with the recipe that built its libelf.  A build
# on an older base sets EMBERBSD_MESA_BASE_LIBELF_RECIPE to the
# devel/elftoolchain directory of that Ports revision.
_EMBERBSD_MESA_LIBELF_RECIPE=	${EMBERBSD_MESA_BASE_LIBELF_RECIPE:U${.CURDIR:H:H}/devel/elftoolchain}
_EMBERBSD_MESA_LIBELF_CHECK=	${TOOL_PYTHONBIN:Q} -B -E -S ${FILESDIR:Q}/check-base-libelf.py \
	--base-recipe ${_EMBERBSD_MESA_LIBELF_RECIPE:Q} \
	--sdk-source ${EMBERBSD_SDK_SOURCE:U:Q} \
	--target-root ${_EMBERBSD_MESA_LIBELF_ROOT:Q} \
	--buildlink-dir ${BUILDLINK_DIR:Q} \
	--mode ${_EMBERBSD_MESA_LIBELF_MODE:Q} --arch ${MACHINE_ARCH:Q}
.endif
pre-configure:
	@if ! ${CMP} -s ${WRKSRC}/include/EGL/eglplatform.h ${BUILDLINK_DIR}/include/EGL/eglplatform.h; then ${CP} ${BUILDLINK_DIR}/include/EGL/eglplatform.h ${WRKSRC}/include/EGL/eglplatform.h; fi
	@if ! ${CMP} -s ${WRKSRC}/include/KHR/khrplatform.h ${BUILDLINK_DIR}/include/KHR/khrplatform.h; then ${CP} ${BUILDLINK_DIR}/include/KHR/khrplatform.h ${WRKSRC}/include/KHR/khrplatform.h; fi
	${TEST} -x ${TOOL_PYTHONBIN:Q}
	${_EMBERBSD_MESA_ELF_CHECK} --check-sdk
	${TOOL_PYTHONBIN} -c 'import sys, mako, packaging, yaml; assert sys.version_info[:2] == tuple(map(int, "${PYVERSSUFFIX}".split(".")))'
.if ${MACHINE_ARCH} == "x86_64" && empty(PKG_OPTIONS:Msoftpipe-only)
	${_EMBERBSD_MESA_LIBELF_CHECK}
.endif
.if ${USE_CROSS_COMPILE:tl} == "yes" && !empty(PKG_OPTIONS:Mwayland)
	${TEST} "$$(${TOOLS_CMD.pkg-config} --modversion wayland-client)" = 1.26.0
.endif
.if ${USE_CROSS_COMPILE:tl} == "yes" && empty(PKG_OPTIONS:Msoftpipe-only)
	${TEST} "$$(${LLVM_CONFIG_PATH} --host-target)" = ${_EMBERBSD_MESA_LLVM_TRIPLE:Q}
	${TEST} "$$(${LLVM_CONFIG_PATH} --prefix)" = ${_EMBERBSD_LLVM_SYSROOT:Q}/usr/pkg
	${TEST} "$$(${LLVM_CONFIG_PATH} --includedir)" = ${_EMBERBSD_LLVM_SYSROOT:Q}/usr/pkg/include
	${TEST} "$$(${LLVM_CONFIG_PATH} --libdir)" = ${_EMBERBSD_LLVM_SYSROOT:Q}/usr/pkg/lib
.endif
.if empty(PKG_OPTIONS:Msoftpipe-only)
	${TEST} -x ${LLVM_CONFIG_PATH:Q}
	${TEST} "$$(${LLVM_CONFIG_PATH} --version)" = 23.1.8
	${TEST} "$$(${LLVM_CONFIG_PATH} --shared-mode --link-shared)" = shared
	${TEST} "$$(${LLVM_CONFIG_PATH} --has-rtti)" = YES
	${LLVM_CONFIG_PATH} --link-shared --libs core executionengine orcjit native > /dev/null
.endif
post-install:
	${_EMBERBSD_MESA_ELF_CHECK} --library-dir ${_EMBERBSD_MESA_STAGED_LIB:Q}

.include "../../graphics/egl-headers/buildlink3.mk"
.include "../../x11/libdrm/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../textproc/expat/buildlink3.mk"
.include "../../devel/libudev-bsd/buildlink3.mk"
.if !empty(PKG_OPTIONS:Mwayland)
BUILDLINK_API_DEPENDS.wayland+= wayland>=1.26.0nb1
.include "../../devel/wayland/buildlink3.mk"
BUILDLINK_API_DEPENDS.wayland-protocols+= wayland-protocols>=1.49
.include "../../devel/wayland-protocols/buildlink3.mk"
.endif
BUILDLINK_API_DEPENDS.libX11+= libX11>=1.6
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../x11/libXrandr/buildlink3.mk"
.include "../../x11/libXxf86vm/buildlink3.mk"
BUILDLINK_API_DEPENDS.libxcb+= libxcb>=1.13
.include "../../x11/libxcb/buildlink3.mk"
BUILDLINK_API_DEPENDS.libxshmfence+= libxshmfence>=1.1
.include "../../x11/libxshmfence/buildlink3.mk"
.include "../../x11/xorgproto/buildlink3.mk"
.include "../../x11/xcb-proto/buildlink3.mk"
.include "../../lang/python/tool.mk"
.include "../../devel/meson/build.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/atomic64.mk"
.include "../../mk/bsd.pkg.mk"

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${_TOOLS_USE_PKGSRC.flex:Uyes:tl} != "no"
PKG_FAIL_REASON+= "Mesa cross builds require installed native Flex satisfying FLEX_REQD=${FLEX_REQD} at ${TOOLBASE}/bin/flex"
.endif
