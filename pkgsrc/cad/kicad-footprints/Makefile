# $NetBSD: Makefile,v 1.19 2024/11/23 09:42:38 mef Exp $

.include "../../cad/kicad10/version.mk"
DISTNAME=	kicad-footprints-${KICAD_VERSION}
CATEGORIES=	cad
MASTER_SITES=	${MASTER_SITE_GITLAB:=kicad/libraries/}
GITLAB_RELEASE=	${PKGVERSION_NOREV}
EXTRACT_SUFX=	.tar.bz2

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.kicad.org/
COMMENT=	Component footprints for the PCB CAD software
LICENSE=	cc-by-sa-v4.0

USE_LANGUAGES=	# none

# Origin: EmberBSD contributors (AI-assisted). Keep the upstream license exception.
INSTALLATION_DIRS+=	share/doc/${PKGBASE}

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE.md ${DESTDIR}${PREFIX}/share/doc/${PKGBASE}/LICENSE.md

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
