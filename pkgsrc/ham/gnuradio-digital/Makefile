# $NetBSD: Makefile,v 1.94 2026/12/18 13:32:44 wiz Exp $

PKGNAME=	gnuradio-digital-${VERSION}
PKGREVISION=	20
COMMENT=	Digital related algorithms for GNU Radio

.include "../../ham/gnuradio-core/Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_DIGITAL=ON

.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
