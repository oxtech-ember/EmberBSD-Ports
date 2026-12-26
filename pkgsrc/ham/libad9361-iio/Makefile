# $NetBSD$
DISTNAME=	libad9361-iio-0.3
PKGREVISION=	1
CATEGORIES=	ham
MASTER_SITES=	${MASTER_SITE_GITHUB:=analogdevicesinc/}
GITHUB_PROJECT=	libad9361-iio
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/analogdevicesinc/libad9361-iio
COMMENT=	AD9361 and AD9364 configuration library over IIO
LICENSE=	gnu-lgpl-v2.1

USE_LANGUAGES=	c

# The upstream package has no libiio 1.x API migration. Build against the
# official ABI 0 compatibility header and library shipped by libiio 1.0.0.
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5
CMAKE_CONFIGURE_ARGS+=	-DINSTALL_LIB_DIR=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DLIBIIO_INCLUDEDIR=${LIBIIO_COMPAT_INCLUDE}
CMAKE_CONFIGURE_ARGS+=	-DLIBIIO_LIBRARIES:STRING=${LIBIIO_COMPAT_LINK}
CMAKE_CONFIGURE_ARGS+=	-DOSX_PACKAGE=OFF
CMAKE_CONFIGURE_ARGS+=	-DPYTHON_BINDINGS=OFF
CMAKE_CONFIGURE_ARGS+=	-DMATLAB_BINDINGS=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_DOC=OFF

# The upstream default target also builds hardware test programs. The package
# needs only the shared library and does not run against attached hardware.
BUILD_TARGET=	ad9361

.include "../../devel/cmake/build.mk"
BUILDLINK_API_DEPENDS.libiio+=	libiio>=1.0.0
.include "../../devel/libiio/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
