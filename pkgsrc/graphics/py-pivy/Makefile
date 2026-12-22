# $NetBSD$

DISTNAME=	pivy-0.6.11
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	graphics python
MASTER_SITES=	${MASTER_SITE_GITHUB:=coin3d/}
GITHUB_PROJECT=	pivy
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/coin3d/pivy
COMMENT=	Python bindings for Coin and SoQt
LICENSE=	isc

USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config
TOOL_DEPENDS+=	swig4>=4.0:../../devel/swig4

# SWIG no longer defines the Python 2 macros.
SUBST_CLASSES+=		python3
SUBST_STAGE.python3=	pre-configure
SUBST_SED.python3=	-e 's/PyInt_AsLong/PyLong_AsLong/g' -e 's/PyInt_FromLong/PyLong_FromLong/g'
SUBST_SED.python3+=	-e 's/PyString_Check/PyBytes_Check/g'
SUBST_FILES.python3+=	Inventor/SbImage.i
SUBST_FILES.python3+=	Inventor/SbVec2s.i
SUBST_FILES.python3+=	Inventor/SbVec3s.i
SUBST_FILES.python3+=	Inventor/actions/SoCallbackAction.i
SUBST_FILES.python3+=	Inventor/actions/SoGLRenderAction.i
SUBST_FILES.python3+=	Inventor/collision/SoIntersectionDetectionAction.i
SUBST_FILES.python3+=	Inventor/fields/SoMFBool.i
SUBST_FILES.python3+=	Inventor/fields/SoMFEnum.i
SUBST_FILES.python3+=	Inventor/fields/SoMFInt32.i
SUBST_FILES.python3+=	Inventor/fields/SoMFShort.i
SUBST_FILES.python3+=	Inventor/fields/SoMFUInt32.i
SUBST_FILES.python3+=	Inventor/fields/SoMFUShort.i

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DPIVY_USE_QT6=ON
CMAKE_CONFIGURE_ARGS+=	-DPIVY_Python_SITEARCH=${PREFIX}/${PYSITELIB}
CMAKE_CONFIGURE_ARGS+=	-DSWIG_EXECUTABLE:FILEPATH=${TOOLBASE}/bin/swig4.0
CMAKE_CONFIGURE_ARGS+=	-DPython_EXECUTABLE:FILEPATH=${TOOL_PYTHONBIN}
CMAKE_CONFIGURE_ARGS+=	-DPython_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${PYINC}

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../lang/python/pyversion.mk"
PLIST_SUBST+=		PYSITELIB=${PYSITELIB}
.include "../../lang/python${_PYTHON_VERSION}/buildlink3.mk"
.include "../../graphics/coin3d/buildlink3.mk"
.include "../../x11/soqt/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
