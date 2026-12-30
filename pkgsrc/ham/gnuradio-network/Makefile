# $NetBSD: Makefile,v 1.67 2026/09/02 19:03:00 wiz Exp $

PKGNAME=	gnuradio-network-${VERSION}
PKGREVISION=	15
COMMENT=	Network blocks for GNU Radio

.include "../../ham/gnuradio-core/Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_NETWORK=ON

.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
