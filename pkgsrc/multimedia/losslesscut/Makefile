# This recipe and its NetBSD integration were prepared with AI assistance.

DISTNAME=	losslesscut-3.70.2
CATEGORIES=	multimedia
LOSSLESSCUT_COMMIT=	2610284b6c9a68db124a7a2ef436464ce41ea1d2
LOSSLESSCUT_SOURCE=	${DISTNAME}-${LOSSLESSCUT_COMMIT}.tar.gz
DISTFILES=	${LOSSLESSCUT_SOURCE}
SITES.${LOSSLESSCUT_SOURCE}=	-https://codeload.github.com/mifi/lossless-cut/tar.gz/${LOSSLESSCUT_COMMIT}
EXTRACT_ONLY=	${LOSSLESSCUT_SOURCE}
WRKSRC=		${WRKDIR}/lossless-cut-${LOSSLESSCUT_COMMIT}

MAINTAINER=	oxtech-ember@users.noreply.github.com
HOMEPAGE=	https://github.com/mifi/lossless-cut
COMMENT=	Lossless video and audio editor
LICENSE=	gnu-gpl-v2
ONLY_FOR_PLATFORM=	NetBSD-*-*

DEPENDS+=	electron>=45.4.1<46:../../devel/electron44
DEPENDS+=	ffmpeg9>=9:../../multimedia/ffmpeg9
DEPENDS+=	hicolor-icon-theme>=0.18:../../graphics/hicolor-icon-theme

USE_LANGUAGES=	# none
USE_TOOLS+=	mktemp tar
INSTALLATION_DIRS=	bin lib/losslesscut share/applications \
			share/doc/losslesscut share/icons/hicolor/scalable/apps

.include "../../mk/bsd.prefs.mk"

# Yarn selects host executables from the upstream lockfile. Store the cache
# by source and native platform, and verify every archive again offline.
LOSSLESSCUT_CACHE=	${DISTDIR}/${DISTNAME}-${LOSSLESSCUT_COMMIT}-yarn-${NATIVE_MACHINE_PLATFORM}.tar.gz

.PHONY: losslesscut-check-build-tools
post-fetch: do-fetch .WAIT losslesscut-check-build-tools
	${RUN} set -e; \
	if ${TEST} ! -f ${LOSSLESSCUT_CACHE:Q}; then \
		${EMBERBSD_CROSS_BUILD_PYTHON:Q} -I -B ${FILESDIR:Q}/verify-source.py \
		    ${DISTDIR:Q}/${LOSSLESSCUT_SOURCE:Q} ${DISTINFO_FILE:Q}; \
		tmpdir=$$(${MKTEMP} -d ${DISTDIR:Q}/.losslesscut-cache.XXXXXXXX); \
		trap '${RM} -rf "$$tmpdir"' EXIT; \
		trap 'exit 1' HUP INT TERM; \
		${TAR} -xf ${DISTDIR:Q}/${LOSSLESSCUT_SOURCE:Q} -C "$$tmpdir"; \
		cd "$$tmpdir/lossless-cut-${LOSSLESSCUT_COMMIT}"; \
		YARN_NETWORK_CONCURRENCY=${MAKE_JOBS:U1} ${SH} ${FILESDIR:Q}/fetch-yarn-cache.sh ${EMBERBSD_HOST_NODE:Q} \
		    ${EMBERBSD_CROSS_BUILD_PYTHON:Q} "$$tmpdir/yarn-cache.tar.gz"; \
		${MV} "$$tmpdir/yarn-cache.tar.gz" ${LOSSLESSCUT_CACHE:Q}; \
	fi

pre-build: losslesscut-check-build-tools

losslesscut-check-build-tools:
.if !defined(EMBERBSD_HOST_NODE) || empty(EMBERBSD_HOST_NODE:M/*) || !exists(${EMBERBSD_HOST_NODE})
	${FAIL_MSG} "LosslessCut requires an absolute EMBERBSD_HOST_NODE"
.endif
.if !defined(EMBERBSD_CROSS_BUILD_PYTHON) || empty(EMBERBSD_CROSS_BUILD_PYTHON:M/*) || !exists(${EMBERBSD_CROSS_BUILD_PYTHON})
	${FAIL_MSG} "LosslessCut requires an absolute EMBERBSD_CROSS_BUILD_PYTHON"
.endif

do-build:
	cd ${WRKSRC:Q} && GOMAXPROCS=${MAKE_JOBS:U1} RAYON_NUM_THREADS=${MAKE_JOBS:U1} \
	    ${MAKE_ENV} ${SH} ${FILESDIR:Q}/build-payload.sh \
	    ${EMBERBSD_HOST_NODE:Q} ${LOSSLESSCUT_CACHE:Q} ${WRKDIR:Q}/app.asar \
	    ${WRKDIR:Q}/licenses.txt

do-install:
	${INSTALL_DATA} ${WRKDIR:Q}/app.asar ${DESTDIR:Q}${PREFIX:Q}/lib/losslesscut/
	${LN} -s ../../bin/ffmpeg9 ${DESTDIR:Q}${PREFIX:Q}/lib/losslesscut/ffmpeg
	${LN} -s ../../bin/ffprobe9 ${DESTDIR:Q}${PREFIX:Q}/lib/losslesscut/ffprobe
	${SED} -e 's|@PREFIX@|${PREFIX}|g' ${FILESDIR:Q}/losslesscut.sh > ${WRKDIR:Q}/losslesscut
	${INSTALL_SCRIPT} ${WRKDIR:Q}/losslesscut ${DESTDIR:Q}${PREFIX:Q}/bin/losslesscut
	${SED} -e 's|@PREFIX@|${PREFIX}|g' ${FILESDIR:Q}/no.mifi.losslesscut.desktop \
	    > ${WRKDIR:Q}/no.mifi.losslesscut.desktop
	${INSTALL_DATA} ${WRKDIR:Q}/no.mifi.losslesscut.desktop ${DESTDIR:Q}${PREFIX:Q}/share/applications/
	${INSTALL_DATA} ${WRKSRC:Q}/src/renderer/src/icon.svg \
	    ${DESTDIR:Q}${PREFIX:Q}/share/icons/hicolor/scalable/apps/no.mifi.losslesscut.svg
	${INSTALL_DATA} ${WRKSRC:Q}/LICENSE ${WRKDIR:Q}/licenses.txt ${DESTDIR:Q}${PREFIX:Q}/share/doc/losslesscut/

.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../mk/bsd.pkg.mk"
