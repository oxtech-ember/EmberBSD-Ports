# $NetBSD$

DISTNAME=	cpp-base64-20240522
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=ReneNyffenegger/}
GITHUB_PROJECT=	cpp-base64
GITHUB_TAG=	951de609dbe27ce8864dfe47323c4ade96bee86e

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/ReneNyffenegger/cpp-base64
COMMENT=	C++ Base64 encoder and decoder library
LICENSE=	zlib
LICENSE_FILE=	${WRKSRC}/LICENSE

WRKSRC=	${WRKDIR}/cpp-base64-${GITHUB_TAG}

USE_LANGUAGES=	c++
USE_CXX_FEATURES=	c++17
USE_LIBTOOL=	yes

NO_CONFIGURE=	yes

INSTALLATION_DIRS=	include/cpp-base64 lib share/licenses/${PKGBASE}

do-build:
	cd ${WRKSRC} && ${LIBTOOL} --tag=CXX --mode=compile ${CXX} ${CPPFLAGS} ${CXXFLAGS} -c base64.cpp -o base64.lo
	cd ${WRKSRC} && ${LIBTOOL} --tag=CXX --mode=link ${CXX} ${CXXFLAGS} ${LDFLAGS} -o libcppbase64.la base64.lo -rpath ${PREFIX}/lib -version-info 0:0:0

do-install:
	${INSTALL_DATA} ${WRKSRC}/base64.h ${DESTDIR}${PREFIX}/include/cpp-base64/base64.h
	${LIBTOOL} --mode=install ${INSTALL_LIB} ${WRKSRC}/libcppbase64.la ${DESTDIR}${PREFIX}/lib
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/LICENSE

.include "../../mk/bsd.pkg.mk"
