# $NetBSD: Makefile,v 1.18 2024/11/20 01:22:44 mef Exp $

.include "../../cad/kicad10/version.mk"
DISTNAME=	kicad-packages3D-${KICAD_VERSION}
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	cad
MASTER_SITES=	${MASTER_SITE_GITLAB:=kicad/libraries/}
GITLAB_RELEASE=	${PKGVERSION_NOREV}
EXTRACT_SUFX=	.tar.bz2

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.kicad.org/
COMMENT=	3D models for rendering and the MCAD software
LICENSE=	cc-by-sa-v4.0

UNLIMIT_RESOURCES=	cputime

USE_LANGUAGES=	# none

# Origin: EmberBSD contributors (AI-assisted). Keep the upstream license exception.
INSTALLATION_DIRS+=	share/doc/${PKGBASE}

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE.md ${DESTDIR}${PREFIX}/share/doc/${PKGBASE}/LICENSE.md

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
