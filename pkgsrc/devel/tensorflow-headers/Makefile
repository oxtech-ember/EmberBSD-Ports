# Origin: EmberBSD contributors (AI-assisted), TensorFlow Authors.
# Keep the include layout used by TFLite. The two FFT headers belong to fft2d.
TF_HEADERS_VERSION=	2.22.1
DISTNAME=	tensorflow-headers-source-${TF_HEADERS_VERSION}
CATEGORIES=	devel
MASTER_SITES=	https://raw.githubusercontent.com/tensorflow/tensorflow/v${TF_HEADERS_VERSION}/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.tensorflow.org/
COMMENT=	TensorFlow and XLA headers and statistics code for TFLite
LICENSE=	apache-2.0

DEPENDS+=	fft2d-source>=20061228:../../devel/fft2d
NO_ARCH=	yes
NO_BUILD=	yes
NO_CONFIGURE=	yes
EXTRACT_ONLY=	# none
USE_LANGUAGES=	# none
WRKSRC=		${WRKDIR}

_TF_FILES=	eigen_convolution_helpers.h third_party/xla/xla/tsl/framework/convolution/eigen_convolution_helpers.h \
		eigen_spatial_convolutions-inl.h third_party/xla/xla/tsl/framework/convolution/eigen_spatial_convolutions-inl.h \
		philox_random.h third_party/xla/xla/tsl/lib/random/philox_random.h \
		random_distributions_utils.h third_party/xla/xla/tsl/lib/random/random_distributions_utils.h \
		stat_summarizer_options.h tensorflow/core/util/stat_summarizer_options.h \
		stats_calculator.h tensorflow/core/util/stats_calculator.h \
		xla-stat_summarizer_options.h third_party/xla/xla/tsl/util/stat_summarizer_options.h \
		stats_calculator.cc third_party/xla/xla/tsl/util/stats_calculator.cc \
		xla-stats_calculator.h third_party/xla/xla/tsl/util/stats_calculator.h
_TF_DIST=	tf-${TF_HEADERS_VERSION}
_TF_ROOT=	share/tensorflow-headers
DISTFILES=	${_TF_DIST}-LICENSE
SITES.${_TF_DIST}-LICENSE=	-${MASTER_SITES}LICENSE
.for name path in ${_TF_FILES}
DISTFILES+=	${_TF_DIST}-${name}
SITES.${_TF_DIST}-${name}=	-${MASTER_SITES}${path}
.endfor

INSTALLATION_DIRS=	${_TF_ROOT}/third_party/fft2d share/licenses/tensorflow-headers

do-install:
.for name path in ${_TF_FILES}
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/${_TF_ROOT}/${path:H:S,^third_party/xla/,,}
	${INSTALL_DATA} ${DISTDIR}/${_TF_DIST}-${name} \
	    ${DESTDIR}${PREFIX}/${_TF_ROOT}/${path:S,^third_party/xla/,,}
.endfor
.for header in fft.h fft2d.h
	${LN} -s ../../../fft2d-source/${header} \
	    ${DESTDIR}${PREFIX}/${_TF_ROOT}/third_party/fft2d/${header}
.endfor
	${INSTALL_DATA} ${DISTDIR}/${_TF_DIST}-LICENSE \
	    ${DESTDIR}${PREFIX}/share/licenses/tensorflow-headers/LICENSE

.include "../../mk/bsd.pkg.mk"
