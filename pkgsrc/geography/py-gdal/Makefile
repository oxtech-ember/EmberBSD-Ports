# $NetBSD$

PYTHON_VERSIONS_INCOMPATIBLE=	310 311

.include "../../geography/gdal-lib/Makefile.common"
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}

COMMENT=	Translator library for raster geospatial data formats, Python binding

USE_LANGUAGES=	c c++
USE_CXX_FEATURES+=	c++17 charconv

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=77.0.3:../../devel/py-setuptools
TOOL_DEPENDS+=	${PYPKGPREFIX}-wheel>=0:../../devel/py-wheel

# The PyPI sdist contains the generated SWIG wrappers and GDAL utilities.
# It avoids configuring the full GDAL CMake tree just to obtain bindings.
MASTER_SITES=	${MASTER_SITE_PYPI:=g/gdal/}
EXTRACT_SUFX=	.tar.gz

WHEEL_NAME=	gdal-${VERSION_BASE}
USE_PYTEST=	no

# setup.py validates the GDAL library version with the buildlink's host-runnable
# gdal-config script. Compilation and linking use only target buildlink paths.
MAKE_ENV+=	GDAL_CONFIG=${BUILDLINK_DIR}/bin/gdal-config
MAKE_ENV+=	GDAL_PYTHON_INCLUDE_DIRS=${BUILDLINK_DIR}/${PYINC}:${BUILDLINK_DIR}/include
MAKE_ENV+=	GDAL_PYTHON_LIBRARY_DIRS=${BUILDLINK_DIR}/lib
MAKE_ENV+=	GDAL_PYTHON_NUMPY_INCLUDE_DIR=${BUILDLINK_DIR}/${PYSITELIB}/numpy/_core/include

BUILDLINK_API_DEPENDS.gdal-lib+=	gdal-lib>=${VERSION_BASE}
BUILDLINK_FILES.gdal-lib+=	bin/gdal-config
.include "../../geography/gdal-lib/buildlink3.mk"
BUILDLINK_API_DEPENDS.py-numpy+=	${PYPKGPREFIX}-numpy>=2.0.0
.include "../../math/py-numpy/buildlink3.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
