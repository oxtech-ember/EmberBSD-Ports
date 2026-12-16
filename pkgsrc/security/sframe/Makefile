# Origin: EmberBSD (AI-assisted).
DISTNAME= sframe-6a37f061f4eda0c6594c91ecf99b5ff498c8c124
PKGNAME= sframe-0.1.20260923
CATEGORIES= security
MASTER_SITES= -https://github.com/cisco/sframe/archive/6a37f061f4eda0c6594c91ecf99b5ff498c8c124.tar.gz
HOMEPAGE= https://github.com/cisco/sframe/
COMMENT= SFrame media encryption library
LICENSE= 2-clause-bsd

USE_LANGUAGES= c++
USE_CXX_FEATURES+= c++20
CMAKE_CONFIGURE_ARGS+= -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DCRYPTO=OPENSSL_3
USE_BUILTIN.openssl= no
INSTALLATION_DIRS+= share/licenses/sframe
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/sframe/

.include "../../security/openssl/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
