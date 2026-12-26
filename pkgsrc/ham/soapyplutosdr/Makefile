# $NetBSD$
DISTNAME=	SoapyPlutoSDR-0.2.4
PKGNAME=	${DISTNAME:tl}
PKGREVISION=	1
CATEGORIES=	ham
MASTER_SITES=	${MASTER_SITE_GITHUB:=pothosware/}
GITHUB_PROJECT=	SoapyPlutoSDR
GITHUB_TAG=	soapy-plutosdr-${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/pothosware/SoapyPlutoSDR
COMMENT=	SoapySDR module for Pluto SDR devices
LICENSE=	gnu-lgpl-v2.1

USE_LANGUAGES=	c c++
USE_CXX_FEATURES+=	c++11
USE_TOOLS+=	pkg-config

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DLibIIO_INCLUDE_DIR:PATH=${LIBIIO_COMPAT_INCLUDE}
CMAKE_CONFIGURE_ARGS+=	-DLibIIO_LIBRARY:STRING=${LIBIIO_COMPAT_LINK}
CMAKE_CONFIGURE_ARGS+=	-DLibAD9361_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/include
CMAKE_CONFIGURE_ARGS+=	-DLibAD9361_LIBRARY:FILEPATH=${BUILDLINK_DIR}/lib/libad9361.so

.include "../../devel/cmake/build.mk"
BUILDLINK_API_DEPENDS.soapy-sdr+=	soapy-sdr>=0.9.0
.include "../../ham/soapy-sdr/buildlink3.mk"
BUILDLINK_API_DEPENDS.libiio+=	libiio>=1.0.0
.include "../../devel/libiio/buildlink3.mk"
BUILDLINK_API_DEPENDS.libad9361-iio+=	libad9361-iio>=0.3nb1
.include "../../ham/libad9361-iio/buildlink3.mk"
BUILDLINK_API_DEPENDS.libusb1+=	libusb1>=1.0.30nb1
.include "../../devel/libusb1/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
