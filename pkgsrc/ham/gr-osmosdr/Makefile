# $NetBSD: Makefile,v 1.75 2026/08/24 08:42:24 adam Exp $

DISTNAME=	gr-osmosdr-0.2.6
PKGREVISION=	14
CATEGORIES=	ham
# main git repo doesn't allow snapshots to be downloaded
#MASTER_SITES=	https://git.osmocom.org/gr-osmosdr/snapshot/
MASTER_SITES=	${MASTER_SITE_GITHUB:=osmocom/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	gdt@NetBSD.org
HOMEPAGE=	https://git.osmocom.org/gr-osmosdr
COMMENT=	SDR Hardware support for OsmoSDR and so many more
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++17 filesystem

USE_TOOLS+=	pkg-config
.include "../../devel/cmake/build.mk"
# TODO: someday, add option to enable doxygen
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DOXYGEN=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_PYTHON=OFF

.include "../../audio/libsndfile/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/libusb1/buildlink3.mk"
.include "../../devel/orc/buildlink3.mk"
.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../ham/hackrf/buildlink3.mk"
.include "../../ham/rtl-sdr/buildlink3.mk"
.include "../../ham/soapy-sdr/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
