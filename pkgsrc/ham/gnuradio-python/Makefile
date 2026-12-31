# $NetBSD$

PKGNAME=	gnuradio-python-${VERSION}
PKGREVISION=	2
COMMENT=	Python API bindings for GNU Radio

DEPENDS+=	${PYPKGPREFIX}-zmq-[0-9]*:../../net/py-zmq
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

# Select target headers before tool.mk resolves the interpreter role.
PYTHON_FOR_BUILD_ONLY=	no
PY_PATCHPLIST=	yes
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
CMAKE_CONFIGURE_ARGS+=	-DZEROMQ_INCLUDE_DIRS=${BUILDLINK_DIR}/include

.include "../../ham/gnuradio-python/python.mk"

post-patch: patch-python-api
.PHONY: patch-python-api
patch-python-api:
	${RUN} ${PATCH} ${PATCH_ARGS} ${PATCH_FUZZ_FACTOR} < ${.CURDIR:Q}/files/filter-api.patch
	${RUN} ${PATCH} ${PATCH_ARGS} ${PATCH_FUZZ_FACTOR} < ${.CURDIR:Q}/files/import-order.patch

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
REPLACE_PYTHON+=	gr-fec/python/fec/polar/polar_channel_construction
REPLACE_PYTHON+=	gr-network/python/network/*.py
REPLACE_PYTHON+=	gr-pdu/python/pdu/*.py
REPLACE_PYTHON+=	gr-zeromq/python/zeromq/*.py

.include "../../audio/libsndfile/buildlink3.mk"
.include "../../graphics/py-cairo/buildlink3.mk"
BUILDLINK_API_DEPENDS.gnuradio-core+=	gnuradio-core>=${VERSION}
.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../ham/soapy-sdr/buildlink3.mk"
.include "../../math/gsl/buildlink3.mk"
.include "../../net/zeromq/buildlink3.mk"
.include "../../net/cppzmq/buildlink3.mk"

.include "../../lang/python/extension.mk"
.include "../../lang/python/application.mk"
.include "../../mk/bsd.pkg.mk"
