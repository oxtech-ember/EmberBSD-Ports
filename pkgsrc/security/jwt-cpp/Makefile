# SPDX-License-Identifier: MIT
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	jwt-cpp-v0.7.3
PKGNAME=	jwt-cpp-${DISTNAME:S/jwt-cpp-v//}
CATEGORIES=	security
MASTER_SITES=	https://github.com/Thalhammer/jwt-cpp/releases/download/v${PKGVERSION_NOREV}/

HOMEPAGE=	https://github.com/Thalhammer/jwt-cpp
COMMENT=	Header-only C++ JSON Web Token library
LICENSE=	mit

EXTRACT_DIR=	${WRKSRC}
USE_LANGUAGES=	c++
USE_CXX_FEATURES=	c++11
CMAKE_REQD+=	3.14
CMAKE_CONFIGURE_ARGS+=	-DJWT_BUILD_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DJWT_DISABLE_PICOJSON=ON
CMAKE_CONFIGURE_ARGS+=	-DJWT_CMAKE_FILES_INSTALL_DIR=lib/cmake/jwt-cpp
INSTALLATION_DIRS+=	share/licenses/jwt-cpp

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/jwt-cpp/LICENSE

.include "../../security/openssl/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
