# $NetBSD: Makefile,v 1.4 2026/02/13 10:52:25 adam Exp $

PKGNAME=	${DISTNAME:S/-/19-client-/}
COMMENT=	PostgreSQL database client programs

.include "../../databases/postgresql19/Makefile.common"

USE_TOOLS+=		gzip msgfmt perl tar
CONFIGURE_ARGS+=	--with-openssl
CONFIGURE_ARGS+=	--with-zlib

# Override INSTALL script to avoid unprivileged user/group
# leaking into the binary package
CONFIGURE_ARGS+=	INSTALL=${INSTALL:Q}\ -c

.include "../../mk/bsd.prefs.mk"

.if ${OPSYS} == "Cygwin"
INSTALLATION_DIRS+=	bin
.endif

.if ${OPSYS} == "NetBSD"
# The client installs no time-zone data; initdb reads the base system's
# zone files. This also avoids running a build-machine zic when
# cross-compiling, which configure requires otherwise.
CONFIGURE_ARGS+=	--with-system-tzdata=/usr/share/zoneinfo
.endif

# The thread-safety test in ${WRSRC}/src/tools/thread does not pass on
# NetBSD earlier than 4.0 or DragonFly.
.if (${OPSYS} == "NetBSD" && ${OPSYS_VERSION} < 040000) || \
    ${OPSYS} == "DragonFly" || ${OPSYS} == "OpenBSD"
PGSQL_THREAD_SAFETY?=	no
.endif
PGSQL_THREAD_SAFETY?=	yes
BUILD_DEFS+=		PGSQL_THREAD_SAFETY

.if ${PGSQL_THREAD_SAFETY:tl} == yes
.  include "../../mk/pthread.buildlink3.mk"
.endif

BUILD_DIRS+=	src/include/catalog
BUILD_DIRS+=	src/fe_utils
INSTALL_DIRS=	src/include
INSTALL_DIRS+=	src/common
INSTALL_DIRS+=	src/port
INSTALL_DIRS+=	src/interfaces
INSTALL_DIRS+=	src/bin
BUILD_DIRS+=	${INSTALL_DIRS}
# Without this, the Darwin build fails (related to -bundle_loader).
BUILD_DIRS+=	src/backend

.for f in pg_service.conf psqlrc
CONF_FILES+=	share/postgresql/${f}.sample ${PKG_SYSCONFDIR}/${f}
.endfor

.include "../../devel/zlib/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"

# pg_config reports the compiler flags of the build.  Drop the flags that name
# build directories, so that libpgcommon and pg_config do not store them.
SUBST_CLASSES+=		pgcfg
SUBST_STAGE.pgcfg=	pre-configure
SUBST_MESSAGE.pgcfg=	Removing build directories from the values that pg_config reports.
SUBST_FILES.pgcfg=	src/common/Makefile
SUBST_SED.pgcfg=	-e '/^override CPPFLAGS += -DVAL_/s|$$(\([A-Z_]*\))|$$(filter-out -I/build/% -L/build/% -ffile-prefix-map=/build/%,$$(\1))|'

SUBST_CLASSES+=		pgxs
SUBST_STAGE.pgxs=	post-build
SUBST_MESSAGE.pgxs=	Fixing workdir tools references in pgxs Makefile
SUBST_FILES.pgxs=	src/Makefile.global
SUBST_SED.pgxs=		-e 's,${TOOLS_CMD.bison},${TOOLS_PATH.bison},'
SUBST_SED.pgxs+=	-e 's,${TOOLS_CMD.lex},${TOOLS_PATH.lex},'
SUBST_SED.pgxs+=	-e 's,${TOOLS_CMD.mkdir},${TOOLS_PATH.mkdir},'
SUBST_SED.pgxs+=	-e 's,${WRKDIR}/.wrapper/bin/ld,${LD},'
SUBST_SED.pgxs+=	-e 's,${WRKDIR}/.wrapper,${PREFIX},'
SUBST_SED.pgxs+=	-e 's,${WRKSRC},/dev/null,'

.if ${USE_CROSS_COMPILE:tl} == "yes"
# The installed pgxs builds extensions on the target, so name the target's
# paths rather than the build machine's sysroot and tools. The build tree
# keeps the build machine's tools for the install stage.
PGXS_CROSS_SED=	-e 's,${_CROSS_DESTDIR},,g'
.  if ${OPSYS} == "NetBSD"
PGXS_CROSS_SED+=	-e 's,${TOOLBASE}/bin/bsdinstall,/usr/bin/install,'
.  endif
PGXS_CROSS_SED+=	-e 's,${TOOLBASE}/,${LOCALBASE}/,g'
# The installed pgxs names no build directory and no build machine tool.
PGXS_CROSS_SED+=	-e 's, -ffile-prefix-map=/build/[^ ]*,,g'
PGXS_CROSS_SED+=	-e 's, -ffile-prefix-map==,,g'
PGXS_CROSS_SED+=	-e 's,^AR = /build/.*,AR = ar,'
.endif

INSTALLATION_DIRS+=	lib/postgresql/pgxs
INSTALLATION_DIRS+=	lib/postgresql/pgxs/config
INSTALLATION_DIRS+=	lib/postgresql/pgxs/src
INSTALLATION_DIRS+=	lib/postgresql/pgxs/src/makefiles

DEST_PGXS=	${DESTDIR}${PREFIX}/lib/postgresql/pgxs
PGXS_FILES=	config/install-sh
PGXS_FILES+=	src/makefiles/pgxs.mk src/Makefile.global
PGXS_FILES+=	src/Makefile.port src/Makefile.shlib
PGXS_FILES+=	src/nls-global.mk

# On Solaris, avoid conflicts between "${SSLBASE}/include/openssl/des.h"
# and "/usr/include/crypt.h" -- we want the definitions in the former.
.if ${OPSYS} == "SunOS"
post-wrapper:
	touch ${BUILDLINK_DIR}/include/crypt.h
.endif

post-install:
.for file in ${PGXS_FILES}
	${INSTALL_DATA} ${WRKSRC}/${file} ${DEST_PGXS}/${file}
.endfor
.if ${USE_CROSS_COMPILE:tl} == "yes"
	${SED} ${PGXS_CROSS_SED} ${WRKSRC}/src/Makefile.global \
	    > ${WRKDIR}/Makefile.global.target
	${INSTALL_DATA} ${WRKDIR}/Makefile.global.target \
	    ${DEST_PGXS}/src/Makefile.global
.endif

.include "../../mk/bsd.pkg.mk"
