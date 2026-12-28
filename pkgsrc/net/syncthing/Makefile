# $NetBSD: Makefile,v 1.213.2.2 2026/11/11 20:32:09 maya Exp $

DISTNAME=	syncthing-source-v2.2.0
PKGNAME=	${DISTNAME:S,source-v,,}
CATEGORIES=	net
MASTER_SITES=	${MASTER_SITE_GITHUB:=syncthing/}
GITHUB_RELEASE=	v${PKGVERSION_NOREV}

COMMENT=	Keeps directories in sync across hosts
HOMEPAGE=	https://syncthing.net/
MAINTAINER=	gdt@NetBSD.org
LICENSE=	mpl-2.0

# This package is broken on NetBSD i386 and probably armv[67], because
# github.com/shirou/gopsutil/v4/disk lacks NetBSD support for these CPUs.

# The 'zillode' dependency calls the compiler on certain archs.
# Go does not support -buildmode=pie on NetBSD. Do not append -pie to cgo's -no-pie.
MKPIE_SUPPORTED=	no
USE_LANGUAGES=		c

# Otherwise binary fails to start with "Cannot write-enable text segment"
MKPIE_SUPPORTED=	no

WRKSRC=			${WRKDIR}/syncthing
NO_CONFIGURE=		yes
INSTALLATION_DIRS=	bin share/applications

CHECK_RELRO_SKIP+=	bin/syncthing

GOFLAGS+=		-mod=mod
MAKE_ENV+=		GOFLAGS=${GOFLAGS:Q}
MAKE_ENV+=		CGO_ENABLED=1
MAKE_ENV+=		CGO_CFLAGS="-I${BUILDLINK_DIR}/include"
MAKE_ENV+=		CGO_LDFLAGS="-L${BUILDLINK_DIR}/lib -lsqlite3"

.include "../../mk/bsd.prefs.mk"

PKG_SYSCONFSUBDIR=	syncthing

SYNCTHING_USER?=	syncthing
SYNCTHING_GROUP?=	syncthing

PKG_GROUPS_VARS+=	SYNCTHING_GROUP
PKG_USERS_VARS+=	SYNCTHING_USER

BUILD_DEFS+=		VARBASE

OWN_DIRS_PERMS+=	${PKG_SYSCONFDIR} ${SYNCTHING_USER} ${SYNCTHING_GROUP} 0755
OWN_DIRS_PERMS+=	${VARBASE}/db/syncthing ${SYNCTHING_USER} ${SYNCTHING_GROUP} 0755

PKG_GROUPS=			${SYNCTHING_GROUP}
PKG_USERS=			${SYNCTHING_USER}:${SYNCTHING_GROUP}
PKG_HOME.${SYNCTHING_USER}=	${VARBASE}/db/syncthing

FILES_SUBST+=		SYNCTHING_USER=${SYNCTHING_USER}
FILES_SUBST+=		SYNCTHING_GROUP=${SYNCTHING_GROUP}

RCD_SCRIPTS+=		syncthing

do-build:
	${PRINTF} '%s\n' '#!/bin/sh' 'CGO_ENABLED=1' 'export CGO_ENABLED' 'exec ${GO} "$$@"' > ${WRKDIR}/go-cgo-wrapper
	${CHMOD} +x ${WRKDIR}/go-cgo-wrapper
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} \
	    GOOS=${NATIVE_GOOS} GOARCH=${NATIVE_GOARCH} CC=${NATIVE_CC} CGO_ENABLED=0 \
	    ${GO} run build.go -no-upgrade \
	    -goos ${GOOS} -goarch ${GOARCH} -cc ${CC} \
	    -version v${PKGVERSION_NOREV} -tags libsqlite3 \
	    -gocmd ${WRKDIR}/go-cgo-wrapper build syncthing

# Binaries other than syncthing proper should perhaps be installed.
do-install:
	${INSTALL_PROGRAM} ${WRKSRC}/syncthing ${DESTDIR}${PREFIX}/bin
	${INSTALL_DATA} ${WRKSRC}/etc/linux-desktop/*.desktop ${DESTDIR}${PREFIX}/share/applications
.for s in 512 256 128 64 32
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/share/icons/hicolor/${s}x${s}/apps
	${INSTALL_DATA} ${WRKSRC}/assets/logo-${s}.png  \
		${DESTDIR}${PREFIX}/share/icons/hicolor/${s}x${s}/apps/syncthing.png
.endfor

.include "go-modules.mk"

.include "../../lang/go/go-module.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../mk/bsd.pkg.mk"
