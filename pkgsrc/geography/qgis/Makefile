# $NetBSD: Makefile,v 1.282 2026/09/03 19:08:15 gdt Exp $

DISTNAME=	qgis-4.4.1
PKGREVISION=	1
CATEGORIES=	geography
MASTER_SITES=	https://qgis.org/downloads/
EXTRACT_SUFX=	.tar.bz2
# Installed render tools use project data. Test fixtures alone exceed 650 MiB.
EXTRACT_USING=	bsdtar
EXTRACT_OPTS_TAR=	--exclude=${DISTNAME}/tests/testdata

MAINTAINER=	gdt@NetBSD.org
#MAINTAINER+=	brook@nmsu.edu
#MAINTAINER+=	bouyer@NetBSD.org
HOMEPAGE=	https://www.qgis.org/
#STATUSPAGE=	https://qgis.org/resources/roadmap/
COMMENT=	Geographic Information System (GIS)
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++20
USE_PKGLOCALEDIR=	yes
USE_TOOLS+=		bison flex perl gmake pkg-config
.include "../../devel/cmake/build.mk"

# minizip/zip.h shadows zip.h (from libzip)
BUILDLINK_TRANSFORM+=	rm:-I${PREFIX}/include/minizip

DEPENDS+=		qca2-qt6-[0-9]*:../../security/qca2-qt6
TOOL_DEPENDS+=		${PYPKGPREFIX}-sip6-[0-9]*:../../x11/py-sip6
TOOL_DEPENDS+=		${PYPKGPREFIX}-qt-builder-[0-9]*:../../x11/py-qt-builder

# PyQt6 QtCore supplies this mapping starting with Qt 6.12.
SUBST_CLASSES+=		qmap
SUBST_STAGE.qmap=	pre-configure
SUBST_FILES.qmap=	python/PyQt6/core/conversions.sip.in
SUBST_SED.qmap=		-e '/^%MappedType QMap<int, int>/,/^};/d'

SUBST_CLASSES+=		poly2tri
SUBST_STAGE.poly2tri=	pre-configure
SUBST_FILES.poly2tri=	src/core/qgstessellator.cpp
SUBST_FILES.poly2tri+=	src/core/mesh/qgsmeshadvancedediting.cpp
SUBST_FILES.poly2tri+=	src/core/mesh/qgsmesheditor.cpp
SUBST_FILES.poly2tri+=	src/core/mesh/qgsmeshforcebypolylines.cpp
SUBST_FILES.poly2tri+=	src/core/mesh/qgstopologicalmesh.cpp
SUBST_SED.poly2tri=	-e 's|"poly2tri.h"|<poly2tri/poly2tri.h>|'

# This is needed to find qca2.
CMAKE_PREFIX_PATH+=	${QTDIR}

# Build the desktop and processing API, with the server outside this package.
# Compiler caching belongs to the common wrappers.
CMAKE_CONFIGURE_ARGS+=	-DWITH_DESKTOP=ON -DWITH_BINDINGS=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_SERVER=OFF -DENABLE_TESTS=OFF -DWITH_PY_COMPILE=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_QTWEBENGINE=OFF -DWITH_3D=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_CCACHE=OFF -DUSE_PRECOMPILED_HEADERS=OFF
CMAKE_CONFIGURE_ARGS+=	-DQWT_DIR=${QWT_DIR}

.for lib in MDAL LAZPERF MESHOPTIMIZER POLY2TRI NLOHMANN_JSON SPATIALINDEX QWT
CMAKE_CONFIGURE_ARGS+=	-DWITH_INTERNAL_${lib}=OFF
.endfor
CMAKE_CONFIGURE_ARGS+=	-DLazPerf_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/include
CMAKE_CONFIGURE_ARGS+=	-DMDAL_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/include
CMAKE_CONFIGURE_ARGS+=	-DQMAKE_EXECUTABLE:FILEPATH=${QT6_QMAKE}
CMAKE_CONFIGURE_ARGS+=	-DQT_PLUGINS_DIR:PATH=${PREFIX}/qt6/plugins
CMAKE_CONFIGURE_ARGS+=	-DPYQT6_MOD_DIR:PATH=${BUILDLINK_DIR}/${PYSITELIB}/PyQt6
CMAKE_CONFIGURE_ARGS+=	-DPython_EXECUTABLE:FILEPATH=${TOOL_PYTHONBIN}
CMAKE_CONFIGURE_ARGS+=	-DPython_HOST_EXECUTABLE:FILEPATH=${TOOL_PYTHONBIN}
CMAKE_CONFIGURE_ARGS+=	-DPython_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${PYINC}
CMAKE_CONFIGURE_ARGS+=	-DPython_LIBRARY:FILEPATH=${BUILDLINK_DIR}/lib/libpython${PYVERSSUFFIX}.so
CMAKE_CONFIGURE_ARGS+=	-DPython_SITEARCH:PATH=${BUILDLINK_DIR}/${PYSITELIB}

# CMake knows which plugins, translations and Python modules were installed.
GENERATE_PLIST+=	${SED} -n 's|^${PREFIX}/||p' \
			${WRKSRC}/${CMAKE_BUILD_DIR}/install_manifest.txt | ${SORT} -u;

DEPENDS+=	${PYPKGPREFIX}-requests-[0-9]*:../../devel/py-requests
DEPENDS+=	${PYPKGPREFIX}-psycopg2-[0-9]*:../../databases/py-psycopg2
DEPENDS+=	${PYPKGPREFIX}-gdal-[0-9]*:../../geography/py-gdal
DEPENDS+=	${PYPKGPREFIX}-jinja2-[0-9]*:../../textproc/py-jinja2
DEPENDS+=	${PYPKGPREFIX}-markupsafe-[0-9]*:../../textproc/py-markupsafe
# for quickosm
DEPENDS+=	${PYPKGPREFIX}-yaml-[0-9]*:../../textproc/py-yaml
# for metasearch
DEPENDS+=	${PYPKGPREFIX}-owslib-[0-9]*:../../geography/py-owslib

PYTHON_VERSIONS_INCOMPATIBLE=	310 311
.include "../../lang/python/pyversion.mk"

.include "../../mk/pgsql.buildlink3.mk"

.include "../../archivers/libzip/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../devel/protobuf/buildlink3.mk"
.include "../../devel/protobuf/host-protoc.mk"
.include "../../geography/draco/buildlink3.mk"
.include "../../geography/gdal-lib/buildlink3.mk"
BUILDLINK_API_DEPENDS.laz-perf+=	laz-perf>=3.4.0nb1
.include "../../geography/laz-perf/buildlink3.mk"
.include "../../geography/libspatialite/buildlink3.mk"
.include "../../geography/mdal/buildlink3.mk"
.include "../../geography/pdal-lib/buildlink3.mk"
.include "../../geography/proj/buildlink3.mk"
.include "../../geography/spatialindex/buildlink3.mk"
.include "../../graphics/exiv2/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../graphics/meshoptimizer/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
.include "../../math/gsl/buildlink3.mk"
.include "../../math/poly2tri/buildlink3.mk"
.include "../../math/py-numpy/buildlink3.mk"
.include "../../security/libtasn1/buildlink3.mk"
.include "../../security/qca2-qt6/buildlink3.mk"
.include "../../security/qt6-qtkeychain/buildlink3.mk"
.include "../../textproc/expat/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../x11/py-qt6/buildlink3.mk"
.include "../../x11/py-qt6-qscintilla/buildlink3.mk"
.include "../../x11/qt6-qscintilla/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../devel/qt6-qt5compat/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../devel/qt6-qtwayland/buildlink3.mk"
.include "../../geography/qt6-qtpositioning/buildlink3.mk"
.include "../../geography/qt6-qtlocation/buildlink3.mk"
.include "../../x11/qt6-qtserialport/buildlink3.mk"
.include "../../x11/qwt6-qt6/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
