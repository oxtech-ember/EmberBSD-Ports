# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# One recipe per source repository. Stage modules in dependency order.
USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++17
USE_TOOLS+=		pax
CMAKE_REQD+=		3.20
PYTHON_FOR_BUILD_ONLY=	tool
TOOL_DEPENDS+=		${PYPKGPREFIX}-ament-package-[0-9]*:../../local-robotics/py-ament-package
TOOL_DEPENDS+=		${PYPKGPREFIX}-catkin-pkg-[0-9]*:../../local-robotics/py-catkin-pkg
TOOL_DEPENDS+=		${PYPKGPREFIX}-setuptools-[0-9]*:../../devel/py-setuptools

ROS_STAGE=		${WRKDIR}/ros-stage
ROS_PREFIX=		${ROS_STAGE}${PREFIX}
ROS_LICENSE?=		LICENSE
ROS_PYTHON=		lib/python${PYVERSSUFFIX}/site-packages
PLIST_SUBST+=		ROS_PYVER=${PYVERSSUFFIX}
INSTALLATION_DIRS+=	share/licenses/${PKGBASE}

# Run only the build interpreter. Expose the pure Python generators and
# package indexes of this recipe and its declared target dependencies.
ROS_ENV=		AMENT_PREFIX_PATH=${ROS_PREFIX}:${BUILDLINK_DIR}
ROS_ENV+=		PYTHONPATH=${ROS_PREFIX}/${ROS_PYTHON}:${BUILDLINK_DIR}/${ROS_PYTHON}
ROS_ENV+=		PYTHONDONTWRITEBYTECODE=1
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DPython3_EXECUTABLE=${TOOL_PYTHONBIN}
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_PROJECT_INCLUDE=${.CURDIR}/../../local-robotics/ros2.cmake
CMAKE_CONFIGURE_ARGS+=	-DROS_MODULE_PREFIX=${ROS_PREFIX}
CMAKE_CONFIGURE_ARGS+=	-DROS_PROVIDER_PREFIX=${BUILDLINK_DIR}

.if defined(ROS_GENERATES_IDL)
TOOL_DEPENDS+=		${PYPKGPREFIX}-empy-[0-9]*:../../textproc/py-empy
TOOL_DEPENDS+=		${PYPKGPREFIX}-lark-[0-9]*:../../lang/py-lark
TOOL_DEPENDS+=		${PYPKGPREFIX}-yaml-[0-9]*:../../textproc/py-yaml
.endif

.if defined(ROS_PYTHON_MODULES)
TOOL_DEPENDS+=		${PYPKGPREFIX}-build-[0-9]*:../../devel/py-build
TOOL_DEPENDS+=		${PYPKGPREFIX}-installer-[0-9]*:../../misc/py-installer
TOOL_DEPENDS+=		${PYPKGPREFIX}-wheel-[0-9]*:../../devel/py-wheel

pre-build:
.for mod in ${ROS_PYTHON_MODULES}
	${RUN} cd ${WRKSRC}/${mod} && ${SETENV} ${MAKE_ENV} ${TOOL_PYTHONBIN} \
	    -m build --wheel --skip-dependency-check --no-isolation
	${RUN} cd ${WRKSRC}/${mod} && ${SETENV} ${INSTALL_ENV} ${TOOL_PYTHONBIN} \
	    -m installer --destdir ${ROS_STAGE} --prefix ${PREFIX} \
	    --executable ${PREFIX}/bin/python${PYVERSSUFFIX} --no-compile-bytecode dist/*.whl
.endfor
.endif

do-configure:
	${RUN} ${MKDIR} ${ROS_PREFIX}

do-build:
.for mod in ${ROS_MODULES}
	${RUN} cd ${WRKSRC} && ${SETENV} ${CONFIGURE_ENV} ${ROS_ENV} cmake \
	    -S ${mod} -B ${CMAKE_BUILD_DIR}/${mod} -G ${_CMAKE_BUILD_SYSTEM:Q} \
	    --install-prefix ${PREFIX} ${CMAKE_CONFIGURE_ARGS}
	${RUN} cd ${WRKSRC}/${CMAKE_BUILD_DIR}/${mod} && \
	    ${SETENV} ${MAKE_ENV} ${ROS_ENV} ${_CMAKE_BUILD_TOOL} ${CMAKE_BUILD_ARGS}
	${RUN} cd ${WRKSRC}/${CMAKE_BUILD_DIR}/${mod} && \
	    ${SETENV} ${INSTALL_ENV} ${ROS_ENV} DESTDIR=${ROS_STAGE} cmake --install .
.endfor

# Upstream install rules can copy source directories with patch backups.
do-install:
	cd ${ROS_PREFIX} && ${PAX} -rw -pp -s '|.*/__pycache__.*||' -s '|.*[.]orig$$||' . ${DESTDIR}${PREFIX}
	${INSTALL_DATA} ${WRKSRC}/${ROS_LICENSE} ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/LICENSE

.include "../../lang/python/tool.mk"
.include "../../devel/cmake/build.mk"
