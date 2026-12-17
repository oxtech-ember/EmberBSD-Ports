# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

DISTNAME=	craft-i18n-b8387ff587855b18c9674844b58fac9e3310e6ae
PKGNAME=	craft-i18n-0.0.20261216
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/storytold/craft-i18n/tar.gz/b8387ff587855b18c9674844b58fac9e3310e6ae

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/storytold/craft-i18n
COMMENT=	Translation catalogs for the ArtCraft desktop applications
LICENSE=	mit OR apache-2.0

USE_LANGUAGES=	# none
NO_CONFIGURE=	yes
NO_BUILD=	yes
INSTALLATION_DIRS=	share/craft-i18n/locales share/licenses/craft-i18n

do-install:
	${RUN} cd ${WRKSRC}/locales && for loc in */; do \
		${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/share/craft-i18n/locales/$$loc; \
		${INSTALL_DATA} $$loc*.tsv ${DESTDIR}${PREFIX}/share/craft-i18n/locales/$$loc; \
	done
	${INSTALL_DATA} ${WRKSRC}/LICENSE-APACHE ${WRKSRC}/LICENSE-MIT \
	    ${WRKSRC}/ATTRIBUTION.md ${DESTDIR}${PREFIX}/share/licenses/craft-i18n/

.include "../../mk/bsd.pkg.mk"
