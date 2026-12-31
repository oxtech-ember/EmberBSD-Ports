# $NetBSD: Makefile,v 1.89 2026/09/02 19:03:00 wiz Exp $

PKGNAME=	gnuradio-vocoder-${VERSION}
PKGREVISION=	21
COMMENT=	All available vocoders in GNU Radio

.include "../../ham/gnuradio-core/Makefile.common"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_GR_VOCODER=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_REQUIRE_FIND_PACKAGE_Codec2=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_GSM=ON

.include "../../ham/codec2/buildlink3.mk"
.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
