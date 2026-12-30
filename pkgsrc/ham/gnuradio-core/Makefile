# $NetBSD: Makefile,v 1.157 2026/12/18 13:32:44 wiz Exp $

PKGNAME=	gnuradio-core-${VERSION}
PKGREVISION=	24
COMMENT=	Core part of GNU Radio, all others need this

.include	"Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_GNURADIO_RUNTIME=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_ANALOG=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_AUDIO=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_BLOCKS=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_CTRLPORT=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_FFT=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_FILTER=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_REQUIRE_FIND_PACKAGE_SNDFILE=ON

# Keep the configured runtime search path. pkgsrc installs the initial
# configuration and preserves local changes on upgrade.
EGDIR=			${PREFIX}/share/examples/gnuradio
INSTALLATION_DIRS+=	share/examples/gnuradio
OWN_DIRS+=		${PKG_SYSCONFDIR}/gnuradio ${PKG_SYSCONFDIR}/gnuradio/conf.d
CONF_FILES+=		${EGDIR}/gnuradio-runtime.conf \
			${PKG_SYSCONFDIR}/gnuradio/conf.d/gnuradio-runtime.conf

post-install:
	${MV} ${DESTDIR}${PREFIX}/etc/gnuradio/conf.d/gnuradio-runtime.conf \
	    ${DESTDIR}${EGDIR}/

.include "../../audio/libsndfile/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
