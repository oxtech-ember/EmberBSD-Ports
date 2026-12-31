# $NetBSD: Makefile,v 1.91 2026/09/02 19:03:00 wiz Exp $

PKGNAME=	gnuradio-uhd-${VERSION}
PKGREVISION=	21
COMMENT=	UHD-based GNU Radio blocks for USRP devices

.include "../../ham/gnuradio-core/Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_UHD=ON

.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../ham/uhd/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
