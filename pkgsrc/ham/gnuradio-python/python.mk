# $NetBSD$
# NumPy 2 provides the _core/include layout used by the target.
BUILDLINK_API_DEPENDS.py-numpy+=	${PYPKGPREFIX}-numpy>=2.0
.include "../../math/py-numpy/buildlink3.mk"
# Keep pybind11 and Python headers on the target Python ABI.
.include "../../devel/py-pybind11/buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=	-Dpybind11_DIR:PATH=${BUILDLINK_DIR}/${PYSITELIB}/pybind11/share/cmake/pybind11
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${PYINC}
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_LIBRARY:FILEPATH=${BUILDLINK_DIR}/lib/libpython${PYVERSSUFFIX}.so
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_MODULE_EXTENSION:STRING=.so
CMAKE_CONFIGURE_ARGS+=	-DPython_NumPy_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${PYSITELIB}/numpy/_core/include

# GR_PYTHON_INSTALL rewrites the shebang after REPLACE_PYTHON has run.
SUBST_CLASSES+=		gr-python
SUBST_STAGE.gr-python=	pre-configure
SUBST_FILES.gr-python=	cmake/Modules/GrPython.cmake
SUBST_SED.gr-python=	-e 's|"/usr/bin/env python"|"${PREFIX}/bin/python${PYVERSSUFFIX}"|'

post-patch:
	${RUN} ${PATCH} ${PATCH_ARGS} ${PATCH_FUZZ_FACTOR} < ${.CURDIR:Q}/../../ham/gnuradio-python/files/target-numpy.patch
