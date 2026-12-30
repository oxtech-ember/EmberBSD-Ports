# $NetBSD: Makefile,v 1.103 2026/09/02 19:03:00 wiz Exp $

PKGNAME=	gnuradio-qtgui-${VERSION}
PKGREVISION=	16
COMMENT=	Qt GUI module of GNU Radio

.include "../../ham/gnuradio-core/Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_QTGUI=ON

EGDIR=			${PREFIX}/share/examples/gnuradio
INSTALLATION_DIRS+=	share/examples/gnuradio
OWN_DIRS+=		${PKG_SYSCONFDIR}/gnuradio ${PKG_SYSCONFDIR}/gnuradio/conf.d
CONF_FILES+=		${EGDIR}/gr-qtgui.conf \
			${PKG_SYSCONFDIR}/gnuradio/conf.d/gr-qtgui.conf

post-install:
	${MV} ${DESTDIR}${PREFIX}/etc/gnuradio/conf.d/gr-qtgui.conf \
	    ${DESTDIR}${EGDIR}/

# Keep Qt-specific changes local to this component.
post-patch:
	${RUN} for patch in ${.CURDIR}/files/*.patch; do \
		${PATCH} -d ${WRKSRC} -p0 -F 0 < "$$patch" || exit 1; \
	done

.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/pkgconfig.mk"
.include "../../x11/qwt6-qt6/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
