# $NetBSD$

.include "../../graphics/vtk/Makefile.common"

PKGNAME=	${DISTNAME:tl}
CATEGORIES=	graphics

COMMENT=	Visualization toolkit for FreeCAD FEM

USE_CXX_FEATURES=	c++17
USE_LANGUAGES=	c c++

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DVTK_LEGACY_REMOVE=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_USE_EXTERNAL=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_BUILD_ALL_MODULES=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_ENABLE_REMOTE_MODULES=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_ENABLE_KITS=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_USE_MPI=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_USE_CUDA=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_USE_TK=OFF
# Keep the optional, internal-only loguru implementation out of the FEM stack.
CMAKE_CONFIGURE_ARGS+=	-DVTK_ENABLE_LOGGING=OFF
# Keep the KWSys import relocatable. Consumers use the target linker.
CMAKE_CONFIGURE_ARGS.NetBSD+=	-DEXECINFO_LIB:STRING=execinfo
CMAKE_CONFIGURE_ARGS+=	-DVTK_BUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_BUILD_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DVTK_FORBID_DOWNLOADS=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_ENABLE_WRAPPING=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_WRAP_PYTHON=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_WRAP_JAVA=OFF
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.if ${OPSYS} == "NetBSD"
# NetBSD has a 64-bit off_t and supplies ftello. Do not run target programs.
CMAKE_CONFIGURE_ARGS+=	-DVTK_REQUIRE_LARGE_FILE_SUPPORT:BOOL=ON
.endif
TOOL_DEPENDS+=	vtk-tools-${VTK_VERSION}:../../devel/vtk-tools
CMAKE_CONFIGURE_ARGS+=	-DVTKCompileTools_DIR=${TOOLBASE}/lib/cmake/vtkcompiletools-${VTK_VERSION:R}
.endif

# Resolve the dependencies of requested modules only. The default groups
# also select parallel I/O, HDF5 and other unrelated readers.
CMAKE_CONFIGURE_ARGS+=	-DVTK_GROUP_ENABLE_StandAlone=DONT_WANT
CMAKE_CONFIGURE_ARGS+=	-DVTK_GROUP_ENABLE_Rendering=DONT_WANT

# FreeCAD FEM and SMESH require these VTK modules.
.for _module in CommonCore CommonDataModel FiltersVerdict IOXML FiltersCore \
                FiltersGeneral IOLegacy FiltersExtraction FiltersSources \
                FiltersGeometry
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_ENABLE_VTK_${_module}=YES
.endfor

# FreeCAD FEM uses the VTK Python wrapper when it is available.
.for _module in WrappingPythonCore RenderingCore InteractionStyle \
                RenderingFreeType RenderingOpenGL2
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_ENABLE_VTK_${_module}=YES
.endfor

# Keep optional GUI integrations out. FreeCAD owns its Qt 6 interface.
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_ENABLE_VTK_GUISupportQt=NO
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_ENABLE_VTK_RenderingQt=NO
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_ENABLE_VTK_ViewsQt=NO

# Use external providers when their CMake targets match VTK's contract.
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_USE_EXTERNAL_VTK_exprtk=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_USE_EXTERNAL_VTK_scn=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_USE_EXTERNAL_VTK_token=ON
CMAKE_CONFIGURE_ARGS+=	-DVTK_MODULE_USE_EXTERNAL_VTK_verdict=ON

.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif

.include "../../devel/cmake/build.mk"
.include "../../archivers/lz4/buildlink3.mk"
.include "../../archivers/xz/buildlink3.mk"
.include "../../devel/token/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../math/exprtk/buildlink3.mk"
.include "../../math/fast_float/buildlink3.mk"
.include "../../textproc/PEGTL/buildlink3.mk"
.include "../../textproc/scnlib/buildlink3.mk"
.include "../../cad/verdict/buildlink3.mk"
.include "../../textproc/expat/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../textproc/jsoncpp/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../textproc/pugixml/buildlink3.mk"
.include "../../textproc/utf8-cpp/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
PLIST_SUBST+=	PYSITELIB=${PYSITELIB}
.include "../../lang/python/tool.mk"
.include "../../lang/python${_PYTHON_VERSION}/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
