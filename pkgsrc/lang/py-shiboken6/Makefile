# $NetBSD$

.include "Makefile.common"

PKGNAME=		${PYPKGPREFIX}-shiboken6-${PYSIDE_VERSION}
CATEGORIES=		lang python
COMMENT=		Python binding runtime for Qt for Python

CONFIGURE_DIR=		sources/shiboken6
TOOL_DEPENDS+=		shiboken6-generator>=${PYSIDE_VERSION}:../../devel/shiboken6-generator
CMAKE_CONFIGURE_ARGS+=	-DQFP_SKIP_WHEEL_INSTALL:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DPython_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${PYINC}
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# pkgsrc Python installs untagged extensions. FindPython cannot infer
# SOABI from the target .so suffix. Use Shiboken's stable ABI explicitly.
CMAKE_CONFIGURE_ARGS+=	-DFORCE_LIMITED_API=ON
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_EXTENSION_SUFFIX=.abi3
CMAKE_CONFIGURE_ARGS+=	-DQFP_SHIBOKEN_HOST_PATH=${TOOLBASE}
CMAKE_CONFIGURE_ARGS+=	-DQFP_PYTHON_TARGET_PATH=${BUILDLINK_DIR}
CMAKE_CONFIGURE_ARGS+=	-DQFP_QT_TARGET_PATH=${BUILDLINK_DIR}/qt6
.endif

.include "../../devel/cmake/build.mk"
.include "../../lang/python${_PYTHON_VERSION}/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
