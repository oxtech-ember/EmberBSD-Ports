# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	gonic-0.23.0
GITHUB_TAG=	v${PKGVERSION_NOREV}
CATEGORIES=	audio
MASTER_SITES=	${MASTER_SITE_GITHUB:=sentriz/}

HOMEPAGE=	https://github.com/sentriz/gonic
COMMENT=	Subsonic-compatible personal music server
LICENSE=	gnu-gpl-v3

DEPENDS+=	ffmpeg9-[0-9]*:../../multimedia/ffmpeg9
DEPENDS+=	daemonize-[0-9]*:../../sysutils/daemonize

# Use the shared SQLite library and FFmpeg probe instead of embedded WASM.
.include "../../databases/sqlite3/go.mk"
GOFLAGS+=	-tags=nowasm,libsqlite3
GO_BUILD_PATTERN=	./cmd/gonic
INSTALLATION_DIRS+=	bin share/examples/gonic

BUILD_DEFS+=	VARBASE
PKG_SYSCONFSUBDIR=	gonic
EGDIR=		${PREFIX}/share/examples/gonic

GONIC_USER?=	gonic
GONIC_GROUP?=	gonic
PKG_GROUPS=	${GONIC_GROUP}
PKG_USERS=	${GONIC_USER}:${GONIC_GROUP}
PKG_GROUPS_VARS=	GONIC_GROUP
PKG_USERS_VARS=	GONIC_USER

CONF_FILES_PERMS+=	${EGDIR}/config ${PKG_SYSCONFDIR}/config \
			${GONIC_USER} ${GONIC_GROUP} 0640
RCD_SCRIPTS=	gonic
FILES_SUBST+=	GONIC_USER=${GONIC_USER}
FILES_SUBST+=	GONIC_GROUP=${GONIC_GROUP}
FILES_SUBST+=	PKG_SYSCONFDIR=${PKG_SYSCONFDIR}
FILES_SUBST+=	VARBASE=${VARBASE}

OWN_DIRS_PERMS+=	${VARBASE}/lib/gonic ${GONIC_USER} ${GONIC_GROUP} 0750
OWN_DIRS_PERMS+=	${VARBASE}/lib/gonic/music ${GONIC_USER} ${GONIC_GROUP} 0750
OWN_DIRS_PERMS+=	${VARBASE}/lib/gonic/podcasts ${GONIC_USER} ${GONIC_GROUP} 0750
OWN_DIRS_PERMS+=	${VARBASE}/lib/gonic/playlists ${GONIC_USER} ${GONIC_GROUP} 0750
OWN_DIRS_PERMS+=	${VARBASE}/cache/gonic ${GONIC_USER} ${GONIC_GROUP} 0750

# The common FFmpeg package installs versioned commands.
SUBST_CLASSES+=		ffmpeg
SUBST_STAGE.ffmpeg=	pre-configure
SUBST_FILES.ffmpeg=	tags/ffprobe/ffprobe.go transcode/transcode.go
SUBST_SED.ffmpeg+=	-e 's|exec.Command("ffprobe"|exec.Command("${PREFIX}/bin/ffprobe9"|g'
SUBST_SED.ffmpeg+=	-e 's|exec.Command("ffmpeg"|exec.Command("${PREFIX}/bin/ffmpeg9"|g'
SUBST_SED.ffmpeg+=	-e 's|`ffmpeg |`${PREFIX}/bin/ffmpeg9 |g'

SUBST_CLASSES+=	paths
SUBST_STAGE.paths=	pre-configure
SUBST_FILES.paths=	gonic.conf
SUBST_SED.paths+=	-e 's,/var/lib/gonic,${VARBASE}/lib/gonic,g'
SUBST_SED.paths+=	-e 's,/var/cache/gonic,${VARBASE}/cache/gonic,g'

.include "go-modules.mk"

post-extract:
	${CP} ${FILESDIR}/gonic.conf ${WRKSRC}/gonic.conf

post-install:
	${INSTALL_DATA} ${WRKSRC}/gonic.conf ${DESTDIR}${EGDIR}/config

.include "../../lang/go/go-module.mk"
.include "../../mk/bsd.pkg.mk"
