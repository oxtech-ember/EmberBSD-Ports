# $NetBSD$

DISTNAME=	CImg_4.1.1
PKGNAME=	${DISTNAME:tl:S/_/-/}
CATEGORIES=	graphics
MASTER_SITES=	https://cimg.eu/files/
EXTRACT_SUFX=	.zip
WRKSRC=		${WRKDIR}/CImg-${PKGVERSION_NOREV}

HOMEPAGE=	https://cimg.eu/
COMMENT=	C++ template library for image processing
LICENSE=	cecill-2.0 OR cecill-c-v1

NO_BUILD=	yes
NO_CONFIGURE=	yes
USE_LANGUAGES=	# none

INSTALLATION_DIRS=	include

do-install:
	${INSTALL_DATA} ${WRKSRC}/CImg.h ${DESTDIR}${PREFIX}/include

.include "../../mk/bsd.pkg.mk"
