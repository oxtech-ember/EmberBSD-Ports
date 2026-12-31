# $NetBSD: Makefile,v 1.107 2026/09/02 19:03:00 wiz Exp $

PKGNAME=	gnuradio-trellis-${VERSION}
PKGREVISION=	21
COMMENT=	Trellis-based encoding and decoding algorithms for GNU Radio

.include "../../ham/gnuradio-core/Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_TRELLIS=ON

TOOL_DEPENDS+=	xmlto-[0-9]*:../../textproc/xmlto

.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../ham/gnuradio-digital/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
