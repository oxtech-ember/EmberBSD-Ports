# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

_FONTS_REV=	435d4e174cef1a0f179d177d1e4be03e2889587b
DISTNAME=	craft-fonts-${_FONTS_REV}
PKGNAME=	craft-fonts-0.0.20261215
CATEGORIES=	fonts
MASTER_SITES=	-https://codeload.github.com/storytold/craft-fonts/tar.gz/${_FONTS_REV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/storytold/craft-fonts
COMMENT=	Shared font assets and manifests for Craft desktop builds
LICENSE=	ofl-v1.1

USE_LANGUAGES=	# none
NO_CONFIGURE=	yes
NO_BUILD=	yes
INSTALLATION_DIRS=	share/craft-fonts/fonts

do-install:
	${INSTALL_DATA} ${WRKSRC}/ATTRIBUTION.md ${DESTDIR}${PREFIX}/share/craft-fonts/
	${RUN} cd ${WRKSRC}/fonts; dest=${DESTDIR}${PREFIX}/share/craft-fonts/fonts; \
	    ${INSTALL_DATA} *manifest.txt "$$dest/"; \
	    for family in */; do \
		${INSTALL_DATA_DIR} "$$dest/$$family"; \
		${INSTALL_DATA} "$$family"* "$$dest/$$family"; \
	    done

.include "../../mk/bsd.pkg.mk"
