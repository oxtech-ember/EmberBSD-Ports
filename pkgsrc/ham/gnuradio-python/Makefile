# $NetBSD$

PKGNAME=	gnuradio-python-${VERSION}
COMMENT=	Python API bindings for GNU Radio

DEPENDS+=	gnuradio-core>=${VERSION}:../../ham/gnuradio-core
DEPENDS+=	gnuradio-channels>=${VERSION}:../../ham/gnuradio-channels
DEPENDS+=	gnuradio-digital>=${VERSION}:../../ham/gnuradio-digital
DEPENDS+=	gnuradio-fec>=${VERSION}:../../ham/gnuradio-fec
DEPENDS+=	gnuradio-network>=${VERSION}:../../ham/gnuradio-network
DEPENDS+=	gnuradio-pdu>=${VERSION}:../../ham/gnuradio-pdu
DEPENDS+=	gnuradio-soapy-sdr>=${VERSION}:../../ham/gnuradio-soapy-sdr
DEPENDS+=	gnuradio-zeromq>=${VERSION}:../../ham/gnuradio-zeromq

do-install:
	cd ${WRKSRC}/${CONFIGURE_DIR}/${CMAKE_BUILD_DIR} && \
		${SETENV} ${INSTALL_ENV} cmake --install . --component pythonapi --strip

.include "../../ham/gnuradio-core/Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_PYTHON=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GNURADIO_RUNTIME=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_ANALOG=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_BLOCKS=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_FFT=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_FILTER=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_CHANNELS=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_DIGITAL=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_FEC=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_NETWORK=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_PDU=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_SOAPY=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_ZEROMQ=ON

# Keep pybind11 and Python headers on the target Python ABI.
PYTHON_FOR_BUILD_ONLY=	no
.include "../../devel/py-pybind11/buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=	-Dpybind11_DIR:PATH=${BUILDLINK_DIR}/${PYSITELIB}/pybind11/share/cmake/pybind11
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${PYINC}
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_LIBRARY:FILEPATH=${BUILDLINK_DIR}/lib/libpython${PYVERSSUFFIX}.so

REPLACE_PYTHON+=	gnuradio-runtime/python/gnuradio/*.py
REPLACE_PYTHON+=	gnuradio-runtime/python/gnuradio/gr/*.py
REPLACE_PYTHON+=	gnuradio-runtime/python/pmt/*.py
REPLACE_PYTHON+=	gr-analog/python/analog/*.py
REPLACE_PYTHON+=	gr-blocks/python/blocks/*.py
REPLACE_PYTHON+=	gr-fft/python/fft/*.py
REPLACE_PYTHON+=	gr-filter/python/filter/*.py
REPLACE_PYTHON+=	gr-channels/python/channels/*.py
REPLACE_PYTHON+=	gr-digital/python/digital/*.py
REPLACE_PYTHON+=	gr-fec/python/fec/*.py
REPLACE_PYTHON+=	gr-fec/python/fec/LDPC/*.py
REPLACE_PYTHON+=	gr-fec/python/fec/polar/*.py
REPLACE_PYTHON+=	gr-network/python/network/*.py
REPLACE_PYTHON+=	gr-pdu/python/pdu/*.py
REPLACE_PYTHON+=	gr-zeromq/python/zeromq/*.py

CMAKE_CONFIGURE_ARGS+=	-DPython_NumPy_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${PYSITELIB}/numpy/_core/include
.include "../../graphics/py-cairo/buildlink3.mk"
.include "../../ham/soapy-sdr/buildlink3.mk"
.include "../../math/gsl/buildlink3.mk"
.include "../../net/zeromq/buildlink3.mk"
.include "../../math/py-numpy/buildlink3.mk"

.include "../../lang/python/extension.mk"
PY_PATCHPLIST=	yes
.include "../../lang/python/application.mk"
.include "../../mk/bsd.pkg.mk"
