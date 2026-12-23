# $NetBSD$

.include "../../graphics/vtk/Makefile.common"

PKGNAME=	vtk-tools-${VTK_VERSION}
CATEGORIES=	devel graphics

COMMENT=	Native VTK compile tools for cross builds

USE_LANGUAGES=	c c++

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_BUILD_COMPILE_TOOLS_ONLY=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_INSTALL_SDK=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_VERSIONED_INSTALL=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_ENABLE_REMOTE_MODULES=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_BUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_BUILD_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_ENABLE_WRAPPING=ON

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
PKG_FAIL_REASON+=	"vtk-tools is a native host package; cross consumers must use TOOL_DEPENDS"
.endif

.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
