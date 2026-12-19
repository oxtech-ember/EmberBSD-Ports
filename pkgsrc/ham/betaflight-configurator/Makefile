# Betaflight Configurator on system Electron (Web Serial).
# Upstream application: https://github.com/betaflight/betaflight-app
# Firmware project named by the requester: https://github.com/betaflight/betaflight
# This recipe and the Electron shell were prepared with AI assistance.

DISTNAME=	betaflight-app-2026.12.2
PKGNAME=	${DISTNAME:S/betaflight-app/betaflight-configurator/}
CATEGORIES=	ham
BF_SOURCE=	${DISTNAME}.tar.gz
BF_LEAFLET=	leaflet-multioptionspolyline-ebd929f3.tar.gz
DISTFILES=	${BF_SOURCE} ${BF_LEAFLET}
SITES.${BF_SOURCE}=	-https://codeload.github.com/betaflight/betaflight-app/tar.gz/refs/tags/${PKGVERSION_NOREV}
SITES.${BF_LEAFLET}=	-https://codeload.github.com/hgoebl/Leaflet.MultiOptionsPolyline/tar.gz/ebd929f3f3c9f0eca9ef13d46ff04533aa1d3116
DIST_SUBDIR=	betaflight-configurator
EXTRACT_ONLY=	${BF_SOURCE}

MAINTAINER=	oxtech-ember@users.noreply.github.com
HOMEPAGE=	https://github.com/betaflight/betaflight-app
COMMENT=	Betaflight flight controller configuration (Electron + Web Serial)
LICENSE=	gnu-gpl-v3

BF_ELECTRON_MIN_PKG_VERSION=	45.3.1
BF_ELECTRON_PKGDIR=	../../devel/electron44
DEPENDS+=	electron>=${BF_ELECTRON_MIN_PKG_VERSION}<46:${BF_ELECTRON_PKGDIR}
TOOL_DEPENDS+=	node-electron-asar>=4.3.1:../../devel/node-electron-asar
BF_ASAR_MODULE=	${TOOLBASE}/lib/node_modules/@electron/asar/lib/asar.js

# Native Node builds the Web UI and the shell. The package uses no target compiler.
USE_LANGUAGES=	# none
NO_CONFIGURE=	yes
INSTALLATION_DIRS+=	bin lib/betaflight-configurator share/applications \
	share/icons/hicolor/128x128/apps share/doc/betaflight-configurator

.include "../../mk/bsd.prefs.mk"
NODEJS_FOR_FETCH= yes
.include "../../lang/nodejs/host-tools.mk"

BF_DIST=	${DISTDIR}/${DIST_SUBDIR}
BF_CACHE=	${BF_DIST}/npm-cache
BF_INPUTS=	${BF_DIST:Q}/${BF_SOURCE:Q} ${BF_DIST:Q}/${BF_LEAFLET:Q} \
		${DISTINFO_FILE:Q} ${BF_CACHE:Q} ${TOOLBASE:Q}/bin/bsdtar

# Source archives have no Git checkout. Never read a parent repository.
SUBST_CLASSES+=		revision
SUBST_STAGE.revision=	post-extract
SUBST_FILES.revision=	vite.config.ts
SUBST_SED.revision=	-e '/^import { getCommitHash } from /d' \
			-e 's/^const commitHash = getCommitHash(.*);/const commitHash = "9ed9a74d";/'

# npm checks the locked archives and fetches missing cache entries.
.PHONY: betaflight-check-build-tools
post-fetch: do-fetch .WAIT nodejs-check-tool
	${TOOLBASE:Q}/bin/node ${FILESDIR:Q}/npm-inputs.mjs fetch ${BF_INPUTS}

pre-build pre-test: betaflight-check-build-tools
betaflight-check-build-tools: nodejs-check-tool
	${RUN}${TEST} -f ${BF_ASAR_MODULE:Q} || ${FAIL_MSG} "Install devel/node-electron-asar in the native tool prefix"

do-build:
	cd ${WRKSRC:Q} && ${TOOLBASE:Q}/bin/node ${FILESDIR:Q}/npm-inputs.mjs build \
	    ${BF_INPUTS}
	cd ${WRKSRC:Q} && ${MAKE_ENV} RAYON_NUM_THREADS=${MAKE_JOBS:U1} \
	    ${TOOLBASE:Q}/bin/node node_modules/vite/bin/vite.js build
	${TOOLBASE:Q}/bin/node ${FILESDIR:Q}/build-shell.mjs \
	    --asar-module ${BF_ASAR_MODULE:Q} --source ${WRKSRC:Q} \
	    --files ${FILESDIR:Q} --work ${WRKDIR:Q}

do-test:
	${TOOLBASE:Q}/bin/node ${PKGDIR:Q}/tests/serial.cjs
	${TOOLBASE:Q}/bin/node ${PKGDIR:Q}/tests/app-paths.cjs

do-install:
	${INSTALL_DATA} ${WRKDIR}/app.asar \
	    ${DESTDIR}${PREFIX}/lib/betaflight-configurator/app.asar
	${SED} 's|@PREFIX@|${PREFIX}|g' ${FILESDIR}/betaflight-configurator.sh \
	    > ${WRKDIR}/betaflight-configurator
	${INSTALL_SCRIPT} ${WRKDIR}/betaflight-configurator \
	    ${DESTDIR}${PREFIX}/bin/betaflight-configurator
	${SED} 's|@PREFIX@|${PREFIX}|g' ${FILESDIR}/betaflight-configurator.desktop \
	    > ${WRKDIR}/org.betaflight.configurator.desktop
	${INSTALL_DATA} ${WRKDIR}/org.betaflight.configurator.desktop \
	    ${DESTDIR}${PREFIX}/share/applications/org.betaflight.configurator.desktop
	${INSTALL_DATA} ${FILESDIR}/betaflight-configurator.png \
	    ${DESTDIR}${PREFIX}/share/icons/hicolor/128x128/apps/org.betaflight.configurator.png
	${INSTALL_DATA} ${PKGDIR}/DESCR \
	    ${DESTDIR}${PREFIX}/share/doc/betaflight-configurator/DESCR

.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../mk/bsd.pkg.mk"
