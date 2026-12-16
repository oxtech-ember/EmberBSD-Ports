# $NetBSD$
# Origin: ArtCraft Team and Unicode. EmberBSD packaging (AI-assisted).

_CRAFT_REV=	a4363336e19f4bdace98c2a4ea05e420e02ebe1c
DISTNAME=	craft-libs-${_CRAFT_REV}
PKGNAME=	craft-icu-data-2.4.0
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/storytold/craft-libs/tar.gz/${_CRAFT_REV}

CLDR_VERSION=	49.0.0
ICU_VERSION=	79.1
CLDR_ARCHIVE=	cldr-${CLDR_VERSION}-json-full.zip
ICU_ARCHIVE=	icu4x-icuexportdata-${ICU_VERSION}.zip
DISTFILES=	${DEFAULT_DISTFILES} ${CLDR_ARCHIVE} ${ICU_ARCHIVE}
SITES.${CLDR_ARCHIVE}=	https://github.com/unicode-org/cldr-json/releases/download/${CLDR_VERSION}/
SITES.${ICU_ARCHIVE}=	https://github.com/unicode-org/icu/releases/download/release-${ICU_VERSION}/
EXTRACT_ONLY=	${DEFAULT_DISTFILES}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/storytold/craft-libs/
COMMENT=	Shared ICU4X locale data for ArtCraft builds
LICENSE=	(mit OR apache-2.0) AND unicode-v3

USE_LANGUAGES=	# none
USE_TOOLS+=	bash:build bsdtar
NO_CONFIGURE=	yes
TOOL_DEPENDS+=	icu4x-datagen-2.4.*:../../devel/icu4x-datagen

# Keep the upstream marker lists. Read both Unicode archives from DISTDIR.
_DATA_DIR=	${WRKSRC}/crates/i18n/data
SUBST_CLASSES+=		offline
SUBST_STAGE.offline=	post-patch
SUBST_FILES.offline=	crates/i18n/data/generate.sh crates/i18n/data/generate-collation.sh
SUBST_SED.offline=	-e 's/^CLDR=.*/CLDR=${CLDR_VERSION}/' \
			-e 's|^ZIP=.*|ZIP="$$CLDR_ZIP"|' \
			-e 's/--cldr-tag "[^"]*"/--cldr-root "$$CLDR_ZIP" --icuexport-root "$$ICU_ZIP"/' \
			-e 's/--cldr-tag [0-9.]* --icuexport-tag [^ ]*/--cldr-root "$$CLDR_ZIP" --icuexport-root "$$ICU_ZIP"/'

INSTALLATION_DIRS=	share/craft-icu-data share/licenses/craft-icu-data
_OUTPUTS=		numbers.postcard dates.postcard collation.postcard locales.rs

do-build:
	${RUN} cd ${_DATA_DIR:Q}; ${RM} -f ${_OUTPUTS}; \
	for generator in generate.sh generate-collation.sh; do \
		${SETENV} ${MAKE_ENV} CACHE=${WRKDIR:Q}/cache \
		    CLDR_ZIP=${DISTDIR:Q}/${CLDR_ARCHIVE} ICU_ZIP=${DISTDIR:Q}/${ICU_ARCHIVE} \
		    ${BASH} "$$generator"; \
	done

do-install:
	${INSTALL_DATA} ${_OUTPUTS:@f@${_DATA_DIR}/${f}@} ${DESTDIR}${PREFIX}/share/craft-icu-data/
	${TOOLBASE}/bin/bsdtar -xOf ${DISTDIR:Q}/${CLDR_ARCHIVE} LICENSE > ${DESTDIR}${PREFIX}/share/licenses/craft-icu-data/UNICODE
	${INSTALL_DATA} ${WRKSRC}/LICENSE-MIT ${WRKSRC}/LICENSE-APACHE ${DESTDIR}${PREFIX}/share/licenses/craft-icu-data/

.include "../../lang/python/tool.mk"
.include "../../mk/bsd.pkg.mk"
