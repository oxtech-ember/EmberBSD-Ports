# $NetBSD$

DISTNAME=	exprtk-0.0.3
CATEGORIES=	math
MASTER_SITES=	${MASTER_SITE_GITHUB:=ArashPartow/}
GITHUB_PROJECT=	exprtk
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.partow.net/programming/exprtk/
COMMENT=	C++ mathematical expression toolkit
LICENSE=	mit

NO_BUILD=	yes
USE_LANGUAGES=	# none

INSTALLATION_DIRS=	include/exprtk lib/cmake/ExprTk

do-install:
	${INSTALL_DATA} ${WRKSRC}/exprtk.hpp ${DESTDIR}${PREFIX}/include/exprtk/exprtk.hpp
	${INSTALL_DATA} ${FILESDIR}/ExprTkConfig.cmake ${DESTDIR}${PREFIX}/lib/cmake/ExprTk/ExprTkConfig.cmake
	${INSTALL_DATA} ${FILESDIR}/ExprTkConfigVersion.cmake ${DESTDIR}${PREFIX}/lib/cmake/ExprTk/ExprTkConfigVersion.cmake

.include "../../mk/bsd.pkg.mk"
