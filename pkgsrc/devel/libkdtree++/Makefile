# $NetBSD$

DISTNAME=	libkdtree-0.7.5
PKGNAME=	libkdtree++-0.7.5
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=nvmd/}
GITHUB_PROJECT=	libkdtree
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/nvmd/libkdtree
COMMENT=	Header-only C++ k-dimensional tree container
LICENSE=	artistic-2.0

USE_LANGUAGES=	# none
NO_BUILD=	yes

INSTALLATION_DIRS= include/kdtree++ share/licenses/libkdtree++

do-install:
	${INSTALL_DATA} ${WRKSRC}/kdtree++/*.hpp ${DESTDIR}${PREFIX}/include/kdtree++/
	${INSTALL_DATA} ${WRKSRC}/COPYING ${DESTDIR}${PREFIX}/share/licenses/libkdtree++/

.include "../../mk/bsd.pkg.mk"
