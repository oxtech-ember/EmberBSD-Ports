# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

.include "../craft-i18n/Makefile.common"
.include "data.mk"

PKGNAME=	craft-proof-data-${CRAFT_I18N_VERSION}
COMMENT=	Spelling and hyphenation data for craft-proof
LICENSE=	${CRAFT_PROOF_LICENSE}
USE_TOOLS+=	sed

# Install only the files that the default craft-proof build embeds.
_PROOF_DIR=	share/craft-i18n/language-data
_PROOF_LICENSES=	share/licenses/craft-proof-data
INSTALLATION_DIRS=	${_PROOF_LICENSES} ${_PROOF_DIR}/ru
INSTALLATION_DIRS+=	${CRAFT_PROOF_EN:@l@${_PROOF_DIR}/${l}@}
INSTALLATION_DIRS+=	${CRAFT_PROOF_PAT:Nen-us:@l@${_PROOF_DIR}/${l}@}

do-install:
	${RUN} cd ${WRKSRC}/language-data; \
	    dest=${DESTDIR}${PREFIX}/${_PROOF_DIR}; \
	    for loc in ${CRAFT_PROOF_EN}; do \
		${INSTALL_DATA} $$loc/LICENCE-SCOWL.txt $$loc/spelling.aff $$loc/spelling.dic "$$dest/$$loc/"; \
	    done; \
	    ${INSTALL_DATA} en-us/en-us.dic en-us/en-extra.txt en-us/en-variants.txt "$$dest/en-us/"; \
	    ${INSTALL_DATA} ru/ru-extra.txt "$$dest/ru/"; \
	    for loc in ${CRAFT_PROOF_PAT}; do \
		${INSTALL_DATA} $$loc/hyphenation.pat "$$dest/$$loc/"; \
		${SED} -n '/^%/p' $$loc/hyphenation.pat > ${DESTDIR}${PREFIX}/${_PROOF_LICENSES}/hyphenation-$$loc.txt; \
	    done
	${INSTALL_DATA} ${WRKSRC}/LICENSE-MIT ${WRKSRC}/ATTRIBUTION.md ${DESTDIR}${PREFIX}/${_PROOF_LICENSES}/

.include "../../mk/bsd.pkg.mk"
