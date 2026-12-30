# $NetBSD$

.include "../../databases/sqlite3/Makefile.common"

DISTNAME=	sqlite-src-${SQLITE3_DISTVERSION}
PKGNAME=	sqlite3-recover-${SQLITE3_VERSION}
CATEGORIES=	databases
EXTRACT_SUFX=	.zip
DISTINFO_FILE=	${.CURDIR}/../../databases/sqlite3/distinfo
PATCHDIR=	${.CURDIR}/../../databases/sqlite3/patches

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.sqlite.org/recovery.html
COMMENT=	SQLite database recovery API

USE_LIBTOOL=		yes
INSTALLATION_DIRS=	include lib
RECOVER_DIR=		${WRKSRC}/ext/recover

do-build:
.for module in dbdata sqlite3recover
	cd ${RECOVER_DIR} && ${LIBTOOL} --tag=CC --mode=compile \
		${CC} ${CPPFLAGS} ${CFLAGS} -c -o ${module}.lo ${module}.c
.endfor
	cd ${RECOVER_DIR} && ${LIBTOOL} --tag=CC --mode=link \
		${CC} ${LDFLAGS} -o libsqlite3recover.la \
		sqlite3recover.lo dbdata.lo -lsqlite3 \
		-rpath ${PREFIX}/lib -version-info 0:0:0

do-install:
	${INSTALL_DATA} ${RECOVER_DIR}/sqlite3recover.h ${DESTDIR}${PREFIX}/include
	cd ${RECOVER_DIR} && ${LIBTOOL} --mode=install ${INSTALL_LIB} \
		libsqlite3recover.la ${DESTDIR}${PREFIX}/lib

# Recovery reads database pages through the SQLite core's dbpage module.
BUILDLINK_API_DEPENDS.sqlite3+=	sqlite3>=3.55.0nb1
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
