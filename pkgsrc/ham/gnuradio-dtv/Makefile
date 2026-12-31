# $NetBSD: Makefile,v 1.91 2026/09/02 19:02:59 wiz Exp $

PKGNAME=	gnuradio-dtv-${VERSION}
PKGREVISION=	21
COMMENT=	Various digital television standards of GNU Radio

.include "../../ham/gnuradio-core/Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_DTV=ON

.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../ham/gnuradio-fec/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
