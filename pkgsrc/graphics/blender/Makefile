# $NetBSD$

.include "Makefile.common"

DISTINFO_FILE=	${.CURDIR}/distinfo
PKGNAME=	${DISTNAME}
COMMENT=	Fully integrated 3D graphics creation suite

.include "../../mk/bsd.prefs.mk"

CXXFLAGS+=	-fmacro-prefix-map=../../.buildlink=${PREFIX}
CXXFLAGS+=	-fmacro-prefix-map=${BUILDLINK_DIR}=${PREFIX}

# NetBSD uses init and fini arrays. The executable has no _init or _fini symbol.
.if ${OPSYS} == "NetBSD"
SUBST_CLASSES+=		elfmap
SUBST_STAGE.elfmap=	pre-configure
SUBST_FILES.elfmap=	source/creator/symbols_unix.map
SUBST_SED.elfmap=	-e '/^  _init;$$/d' -e '/^  _fini;$$/d'
.endif

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
TOOL_DEPENDS+=	blender-tools>=${BLENDER_VERSION}:../../devel/blender-tools
TOOL_DEPENDS+=	gettext-tools>=1.0:../../devel/gettext-tools
TOOL_DEPENDS+=	wayland>=1.22:../../devel/wayland
CMAKE_CONFIGURE_ARGS+=	-DBLENDER_HOST_TOOLS_DIR:PATH=${TOOLBASE}/bin
CMAKE_CONFIGURE_ARGS+=	-DBLENDER_HOST_MSGFMT_EXECUTABLE:FILEPATH=${TOOLBASE}/bin/msgfmt
pre-configure: blender-host-tools-check
.PHONY: blender-host-tools-check
blender-host-tools-check:
	${RUN}${TEST} -x ${TOOLBASE:Q}/bin/blender-datatoc && \
	    ${TEST} -x ${TOOLBASE:Q}/bin/blender-makesdna && \
	    ${TEST} -x ${TOOLBASE:Q}/bin/blender-makesrna && \
	    ${TEST} -x ${TOOLBASE:Q}/bin/blender-shader_tool && \
	    ${TEST} -x ${TOOLBASE:Q}/bin/msgfmt && \
	    ${TOOLBASE:Q}/bin/msgfmt --version | ${GREP} -q "gettext-tools) 1.0" || { \
	        echo "Native Blender 5.3.1 generator tools and SDK msgfmt are required" >&2; exit 1; \
	    }
.endif

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++20
USE_TOOLS+=	pkg-config
PYTHON_VERSION_REQD=	315
.include "../../lang/python/pyversion.mk"

# Use the normal application, system Python and system libraries.
CMAKE_CONFIGURE_ARGS+=	-DWITH_MEM_JEMALLOC:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_TBB_MALLOC_PROXY:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_SYSTEM_GFLAGS:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_SYSTEM_GLOG:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_BLENDER:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DWITH_CYCLES:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_CYCLES_OSL:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_CYCLES_PATH_GUIDING:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_CYCLES_CUDA_BINARIES:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_CYCLES_HIP_BINARIES:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_PYTHON:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_PYTHON_NUMPY:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_PYTHON_INSTALL:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_OPENVDB:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_NANOVDB:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_USD:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_METAL_BACKEND:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_TBB:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_INSTALL_PORTABLE:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_LIBS_PRECOMPILED:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_SYSTEM_FREETYPE:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_CODEC_FFMPEG:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_CODEC_SNDFILE:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_OPENAL:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_GHOST_X11:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_GHOST_WAYLAND:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_OPENGL_BACKEND:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_VULKAN_BACKEND:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_VERSION:STRING=3.15
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_ROOT_DIR:PATH=${BUILDLINK_PREFIX.python315}

REPLACE_PYTHON+=	scripts/modules/bl_i18n_utils/merge_po.py
REPLACE_PYTHON+=	scripts/modules/blend_render_info.py

JPEG_ACCEPTED=	libjpeg-turbo
.include "options.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../archivers/minizip-ng/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../audio/openal-soft/buildlink3.mk"
.include "../../audio/libsndfile/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../devel/gmp/buildlink3.mk"
.include "../../devel/libexecinfo/buildlink3.mk"
.include "../../devel/pystring/buildlink3.mk"
BUILDLINK_API_DEPENDS.freetype2+=	freetype2>=2.13.0
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/glu/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../graphics/libepoxy/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../graphics/openexr/buildlink3.mk"
.include "../../graphics/opencolorio/buildlink3.mk"
.if ${MACHINE_ARCH} == "aarch64"
.include "../../devel/sse2neon/buildlink3.mk"
.endif
.include "../../graphics/openimageio/buildlink3.mk"
.include "../../math/ceres-solver/buildlink3.mk"
.include "../../graphics/openjpeg/buildlink3.mk"
.include "../../graphics/embree/buildlink3.mk"
.include "../../graphics/potrace/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/shaderc/buildlink3.mk"
.include "../../parallel/spirv-headers/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
.include "../../graphics/vulkan-headers/buildlink3.mk"
.include "../../graphics/vulkan-loader/buildlink3.mk"
.include "../../graphics/libwebp/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../math/fftw/buildlink3.mk"
.include "../../math/py-numpy/buildlink3.mk"
.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../parallel/threadingbuildingblocks/buildlink3.mk"
.include "../../print/libharu/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../sysutils/dbus/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../textproc/pugixml/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXcursor/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../x11/libXfixes/buildlink3.mk"
.include "../../x11/libXi/buildlink3.mk"
.include "../../x11/libXinerama/buildlink3.mk"
.include "../../x11/libXrandr/buildlink3.mk"
.include "../../x11/libXrender/buildlink3.mk"
.include "../../x11/libspnav/buildlink3.mk"
.include "../../x11/libxkbcommon/buildlink3.mk"
.include "../../devel/wayland/buildlink3.mk"
.include "../../devel/wayland-protocols/buildlink3.mk"
.include "../../lang/python315/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
