# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted). Upstream has no release tags.
DISTNAME=	libwebem-64a5a035e443f38adc3922260d4dfb51914982e5
PKGNAME=	libwebem-1.34.0
CATEGORIES=	www
MASTER_SITES=	-https://codeload.github.com/domoticz/libwebem/tar.gz/${DISTNAME:S/libwebem-//}

HOMEPAGE=	https://github.com/domoticz/libwebem
COMMENT=	Embeddable C++ HTTP, HTTPS and WebSocket server
LICENSE=	modified-bsd AND mit

USE_LANGUAGES=	c++
USE_CXX_FEATURES=	c++17
CMAKE_REQD+=	3.16
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
INSTALLATION_DIRS+=	share/licenses/libwebem

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/libwebem/LICENSE

.include "../../archivers/minizip-ng/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../security/jwt-cpp/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../textproc/jsoncpp/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
