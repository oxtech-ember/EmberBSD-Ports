# $NetBSD$

DISTNAME=	freecad_source_26.3
PKGNAME=	freecad-26.3
PKGREVISION=	1
CATEGORIES=	cad
MASTER_SITES=	https://github.com/FreeCAD/FreeCAD/releases/download/26.3/
PATCHDIR=	${.CURDIR}/patches

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.freecad.org/
COMMENT=	Parametric 3D CAD modeler
LICENSE=	gnu-lgpl-v2.1

# The release archive has files at its root and no enclosing directory.
WRKSRC=		${WRKDIR}
USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++23
USE_TOOLS+=	pkg-config tr

CMAKE_CONFIGURE_ARGS+=	-DBUILD_GUI:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-Dpybind11_DIR=${BUILDLINK_DIR}/${PYSITELIB}/pybind11/share/cmake/pybind11
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_PYTHON_SITE_PACKAGES:STRING=${PYSITELIB}
PLIST_SUBST+=	PYSITELIB=${PYSITELIB}
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_CHECK_PIVY:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_SMESH:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DBUILD_FEM_NETGEN:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_KDL:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_ONDSELSOLVER:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_E57FORMAT:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_PYCXX:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_CLIPPER2:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_KDTREE:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_JSON:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_EXTERNAL_COIN_PIVY:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DEVELOPER_TESTS:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DFREECAD_USE_CCACHE:BOOL=OFF

CRLF_FILES=		src/App/ApplicationPy.cpp \
	src/App/Document.cpp \
	src/App/ProjectFile.cpp \
	src/App/ProjectFile.h \
	src/Base/Persistence.cpp \
	src/Base/Reader.cpp \
	src/Base/Reader.h \
	src/Base/Tools.h \
	src/Base/Writer.cpp \
	src/Base/Writer.h \
	src/Doc/CMakeLists.txt \
	src/Gui/MergeDocuments.cpp \
	src/Gui/MergeDocuments.h \
	src/Gui/SoFCDB.cpp \
	src/Gui/Thumbnail.cpp \
	src/Gui/ViewProvider.cpp \
	src/Mod/Mesh/App/Core/MeshIO.cpp \
	src/Mod/Mesh/Gui/ViewProvider.cpp \
	src/Mod/PartDesign/Gui/ViewProviderHole.cpp \
	src/Mod/Robot/App/PreCompiled.h \
	src/Mod/Robot/App/Robot6Axis.cpp \
	src/Mod/Robot/App/Robot6Axis.h \
	src/Mod/Robot/App/RobotAlgos.cpp \
	src/Mod/Robot/App/RobotAlgos.h \
	src/Mod/Robot/App/Trajectory.cpp \
	src/Mod/Robot/App/Trajectory.h \
	src/Mod/Robot/App/Waypoint.cpp

post-extract:
	${RM} -rf ${WRKSRC}/src/3rdParty/zipios++ ${WRKSRC}/tests/src/zipios++
	${CP} ${FILESDIR}/Archive.cpp ${WRKSRC}/src/Base/Archive.cpp
	${CP} ${FILESDIR}/ArchiveStream.h ${WRKSRC}/src/Base/ArchiveStream.h
.for _file_ in ${CRLF_FILES}
	${TR} -d '\015' < ${WRKSRC}/${_file_} > ${WRKSRC}/${_file_}.lf
	${MV} ${WRKSRC}/${_file_}.lf ${WRKSRC}/${_file_}
.endfor

TOOL_DEPENDS+=	python315>=3.15.3:../../lang/python315
TOOL_DEPENDS+=	py315-lark-[0-9]*:../../lang/py-lark
REPLACE_PYTHON+=	src/Tools/freecad-thumbnailer.in
DEPENDS+=	py315-pivy>=0.6.11:../../graphics/py-pivy
DEPENDS+=	python315>=3.15.3:../../lang/python315

.include "../../mk/bsd.prefs.mk"
# Keep SDK build paths out of installed FreeCAD binaries.
CXXFLAGS+=	-fmacro-prefix-map=../.buildlink=${PREFIX}
CXXFLAGS+=	-fmacro-prefix-map=${BUILDLINK_DIR}=${PREFIX}
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../graphics/libe57format/buildlink3.mk"
.include "../../devel/orocos-kdl/buildlink3.mk"
.include "../../cad/smesh/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../cad/occt/buildlink3.mk"
.include "../../graphics/coin3d/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../graphics/glu/buildlink3.mk"
.include "../../graphics/vtk/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../math/clipper2/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/libkdtree++/buildlink3.mk"
.include "../../devel/ondselsolver/buildlink3.mk"
.include "../../devel/pycxx/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../devel/py-pybind11/buildlink3.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../fonts/harfbuzz/buildlink3.mk"
.include "../../lang/python/application.mk"
.include "../../lang/python315/buildlink3.mk"
.include "../../x11/py-pyside6/buildlink3.mk"
.include "../../lang/py-shiboken6/buildlink3.mk"
.include "../../textproc/icu/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../textproc/xerces-c/buildlink3.mk"
.include "../../textproc/yaml-cpp/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
