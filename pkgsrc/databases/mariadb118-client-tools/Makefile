# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Use the generators from the MariaDB client source.
PKGNAME=	mariadb-client-tools-${DISTNAME:S/^mariadb-//}
COMMENT=	Native generators for MariaDB client cross builds

INSTALLATION_DIRS=	libexec/mariadb-client-tools

do-install:
.for tool in dbug/factorial extra/comp_err scripts/comp_sql strings/uca-dump
	${INSTALL_PROGRAM} ${WRKSRC:Q}/${CMAKE_BUILD_DIR:Q}/${tool} \
	    ${DESTDIR:Q}${PREFIX:Q}/libexec/mariadb-client-tools/${tool:T}
.endfor
	${INSTALL_DATA} ${FILESDIR:Q}/import_executables.cmake \
	    ${DESTDIR:Q}${PREFIX:Q}/libexec/mariadb-client-tools/import_executables.cmake

.include "../../databases/mariadb118-client/Makefile.common"

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
PKG_FAIL_REASON+=	"Build the MariaDB generators for the build host."
.endif

CMAKE_CONFIGURE_ARGS+=	-DWITHOUT_SERVER=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_WSREP=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_LIBFMT=system
BUILD_TARGET=		import_executables

.include "../../databases/mariadb118-client/options.mk"
.include "../../mk/bsd.pkg.mk"
