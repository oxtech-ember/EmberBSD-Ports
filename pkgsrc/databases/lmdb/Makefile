# $NetBSD: Makefile,v 1.31 2026/09/09 09:44:39 adam Exp $

# LMDB has its own release tags in the OpenLDAP project.
LMDB_VERSION=	1.0.4
DISTNAME=	openldap-LMDB_${LMDB_VERSION}
PKGNAME=	lmdb-${LMDB_VERSION}
MASTER_SITES=	${MASTER_SITE_GITHUB:=openldap/}
GITHUB_PROJECT=	openldap
GITHUB_TAG=	LMDB_${LMDB_VERSION}
CATEGORIES=	databases

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.openldap.org/software/repo.html
COMMENT=	Symas Lightning Memory-Mapped Database
LICENSE=	oldap-2.8
LICENSE_FILE=	${WRKSRC}/libraries/liblmdb/LICENSE

USE_GCC_RUNTIME=	yes
USE_TOOLS+=		gmake
USE_LIBTOOL=		yes

BUILD_DIRS=		libraries/liblmdb
MAKE_FLAGS+=		CC=${CC:Q}
MAKE_FLAGS+=		XCFLAGS=${CFLAGS:Q}\ -D_SEM_SEMUN_UNDEFINED
INSTALL_MAKE_FLAGS+=	prefix=${PREFIX}

INSTALLATION_DIRS+=	lib/pkgconfig share/licenses/lmdb
INSTALLATION_DIRS+=	${PKGMANDIR}/man1

SUBST_CLASSES+=		pc
SUBST_STAGE.pc=		pre-configure
SUBST_MESSAGE.pc=	Fixing pkg-config file.
SUBST_FILES.pc+=	lmdb.pc
SUBST_VARS.pc+=		PREFIX PKGVERSION

post-extract:
	${CP} ${FILESDIR}/lmdb.pc ${WRKSRC}

post-install:
	${INSTALL_DATA} ${WRKSRC}/libraries/liblmdb/LICENSE ${DESTDIR}${PREFIX}/share/licenses/lmdb/
	${INSTALL_DATA} ${WRKSRC}/libraries/liblmdb/COPYRIGHT ${DESTDIR}${PREFIX}/share/licenses/lmdb/
	${INSTALL_DATA} ${WRKSRC}/lmdb.pc ${DESTDIR}${PREFIX}/lib/pkgconfig

.include "../../mk/bsd.prefs.mk"

LDFLAGS+=	-lpthread

.if ${OPSYS} == "SunOS" && (${OS_VERSION} == "5.9" || ${OS_VERSION} == "5.10")
LDFLAGS+=	-lrt
.endif

.if ${OPSYS} == "NetBSD"
LDFLAGS+=	-lrt
.endif

.if ${OPSYS} == "Darwin" && ${OPSYS_VERSION} < 100600
.  include "../../devel/macports-legacy-support/buildlink3.mk"
# posix_memalign is missing before 10.6
LDFLAGS+=	-lMacportsLegacySupport
.endif

.include "../../mk/pthread.buildlink3.mk"

.include "../../mk/bsd.pkg.mk"
