# $NetBSD: options.mk,v 1.6 2025/01/10 22:49:54 wiz Exp $

PKG_OPTIONS_VAR=	PKG_OPTIONS.kicad
PKG_SUPPORTED_OPTIONS=	ng-spice wayland tests
PKG_SUGGESTED_OPTIONS=	ng-spice

.include "../../devel/wayland/platform.mk"

.if ${PLATFORM_SUPPORTS_WAYLAND} == "yes"
PKG_SUGGESTED_OPTIONS+=	wayland
.endif

.include "../../mk/bsd.options.mk"

# QA executables are an explicit build choice, separate from the CAD package.
.if !empty(PKG_OPTIONS:Mtests)
.  include "../../devel/turtle/buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=	-DKICAD_BUILD_QA_TESTS=ON
TEST_TARGET=		test
.else
CMAKE_CONFIGURE_ARGS+=	-DKICAD_BUILD_QA_TESTS=OFF
.endif

.if !empty(PKG_OPTIONS:Mng-spice)
.  include "../../cad/ng-spice-shared/buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=		-DKICAD_SPICE=ON
.  if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD"
CMAKE_CONFIGURE_ARGS+=		-DNGSPICE_DLL_DIR:PATH=${BUILDLINK_PREFIX.ng-spice-shared:U${LOCALBASE}}/lib
.  endif
.else
CMAKE_CONFIGURE_ARGS+=		-DKICAD_SPICE=OFF
.endif

.if !empty(PKG_OPTIONS:Mwayland)
.  include "../../devel/wayland/buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=   -DKICAD_WAYLAND=ON
# This conditional matches the conditional in Makefile
# so that it's effectively a test for whether
# KICAD_USE_EGL is enabled.
.  if empty(MESALIB_SUPPORTS_EGL:Myes)
PKG_FAIL_REASON+= "Kicad requires the KICAD_USE_EGL CMake option when using the "
PKG_FAIL_REASON+= "KICAD_WAYLAND CMake option. See the cmake_dependent_option() "
PKG_FAIL_REASON+= "for KICAD_WAYLAND in CMakeLists.txt."
.  endif
.else
CMAKE_CONFIGURE_ARGS+=   -DKICAD_WAYLAND=OFF
.endif
