# $NetBSD$

DISTNAME=	MCAD-2026.11
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	cad
MASTER_SITES=	${MASTER_SITE_GITHUB:=openscad/}
GITHUB_PROJECT=	MCAD
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/openscad/MCAD
COMMENT=	Parametric mechanical component library for OpenSCAD
LICENSE=	gnu-lgpl-v2.1

USE_LANGUAGES=	# none
NO_BUILD=	yes
NO_CONFIGURE=	yes

WRKSRC=		${WRKDIR}/${DISTNAME}
MCAD_DIR=		${PREFIX}/share/openscad/libraries/MCAD
DOCSDIR=	${PREFIX}/share/doc/${PKGBASE}

INSTALLATION_DIRS+=	${MCAD_DIR} ${MCAD_DIR}/bitmap ${DOCSDIR}

do-install:
	${INSTALL_DATA} ${WRKSRC}/*.scad ${DESTDIR}${MCAD_DIR}
	${INSTALL_DATA} ${WRKSRC}/bitmap/*.scad ${DESTDIR}${MCAD_DIR}/bitmap
	${INSTALL_DATA} ${WRKSRC}/bitmap/README ${DESTDIR}${MCAD_DIR}/bitmap
.for doc in README.markdown TODO lgpl-2.1.txt
	${INSTALL_DATA} ${WRKSRC}/${doc} ${DESTDIR}${DOCSDIR}
.endfor

.include "../../mk/bsd.pkg.mk"
