# $NetBSD$

.include "../../lang/py-shiboken6/Makefile.common"

PKGNAME=		${PYPKGPREFIX}-pyside6-${PYSIDE_VERSION}
CATEGORIES=		x11 python
COMMENT=		Python bindings for Qt 6

CONFIGURE_DIR=		sources/pyside6
TOOL_DEPENDS+=		shiboken6-generator>=${PYSIDE_VERSION}:../../devel/shiboken6-generator
CMAKE_CONFIGURE_ARGS+=	-DPython_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${PYINC}
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
CMAKE_CONFIGURE_ARGS+=	-DQFP_SHIBOKEN_HOST_PATH=${TOOLBASE}
CMAKE_CONFIGURE_ARGS+=	-DQFP_NETBSD_TARGET=${MACHINE_GNU_PLATFORM}
CMAKE_CONFIGURE_ARGS+=	-DQFP_NETBSD_SYSROOT=${_CROSS_DESTDIR}
CMAKE_CONFIGURE_ARGS+=	-DQFP_PYTHON_TARGET_PATH=${BUILDLINK_DIR}
CMAKE_CONFIGURE_ARGS+=	-DQFP_QT_TARGET_PATH=${BUILDLINK_DIR}/qt6
.endif
CMAKE_CONFIGURE_ARGS+=	-DQFP_SHIBOKEN_TARGET_PATH=${BUILDLINK_PREFIX.py-shiboken6}
CMAKE_CONFIGURE_ARGS+=	-DMODULES=Core\;Gui\;Widgets\;Network\;Concurrent\;Xml\;Svg\;SvgWidgets\;UiTools\;OpenGL\;OpenGLWidgets\;PrintSupport

# Keep one installed SDK. The separate wheel staging tree duplicates it.
post-install:
	${RM} -f ${DESTDIR:Q}${PREFIX:Q}/PySide6/libpyside6*.so*
	${RM} -f ${DESTDIR:Q}${PREFIX:Q}/lib/wheels/cmake/PySide6/*.cmake
	${RMDIR} ${DESTDIR:Q}${PREFIX:Q}/PySide6 \
	    ${DESTDIR:Q}${PREFIX:Q}/lib/wheels/cmake/PySide6 \
	    ${DESTDIR:Q}${PREFIX:Q}/lib/wheels/cmake \
	    ${DESTDIR:Q}${PREFIX:Q}/lib/wheels

.include "../../devel/cmake/build.mk"
.include "../../lang/python${_PYTHON_VERSION}/buildlink3.mk"
.include "../../lang/py-shiboken6/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
