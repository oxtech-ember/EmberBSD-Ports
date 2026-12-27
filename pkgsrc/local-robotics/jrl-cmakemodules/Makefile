# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	jrl-cmakemodules-2.5.0
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/jrl-umi3218/jrl-cmakemodules/tar.gz/refs/tags/v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/jrl-umi3218/jrl-cmakemodules
COMMENT=	CMake modules used by robotics libraries
LICENSE=	gnu-lgpl-v3 AND gnu-gpl-v3

USE_LANGUAGES=	# none
CMAKE_REQD+=	3.22
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DJRL_CMAKEMODULES_GENERATE_API_DOC=OFF
CMAKE_CONFIGURE_ARGS+=	-DJRL_CMAKEMODULES_BUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DJRL_CMAKEMODULES_INSTALL_V2_ONLY=OFF

INSTALLATION_DIRS+=	share/licenses/jrl-cmakemodules
JRL_DIR=	${DESTDIR}${PREFIX}/share/cmake/jrl-cmakemodules

# Install the CMake modules and templates for consumers. The upstream
# release helpers require a source checkout and maintainer tools.
post-install:
	${RM} -r ${JRL_DIR}/v2/scripts ${JRL_DIR}/github
	${RUN} cd ${JRL_DIR} && ${RM} announce-gen fix-license.sh git-archive-all.py \
	    git-archive-all.sh gitlog-to-changelog pixi.py pyproject.py
	# The CMake module runs this file with its selected Python interpreter.
	${SED} '1{/^#!/d;}' ${WRKSRC}/pypa-metadata.py > ${WRKDIR}/pypa-metadata.py
	${INSTALL_DATA} ${WRKDIR}/pypa-metadata.py ${JRL_DIR}/pypa-metadata.py
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/jrl-cmakemodules/LICENSE
	${PRINTF} '%s\n' ${HOMEPAGE:Q} ${PKGVERSION_NOREV:Q} > ${WRKDIR}/SOURCE
	${INSTALL_DATA} ${WRKDIR}/SOURCE ${DESTDIR}${PREFIX}/share/licenses/jrl-cmakemodules/SOURCE

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
