# Origin: EmberBSD contributors (AI-assisted); upstream shared source owner.
RUY_REV= f63268d9c3acd2c44d938cb92e73d0295ab44f8c
DISTNAME= ruy-${RUY_REV}
PKGNAME= ruy-source-0.0.20261214
CATEGORIES= devel
MASTER_SITES= -https://github.com/google/ruy/archive/${RUY_REV}.tar.gz
HOMEPAGE= https://github.com/google/ruy
COMMENT= Shared ruy upstream source for SDK consumers
LICENSE= apache-2.0
NO_ARCH= yes
NO_BUILD= yes
NO_CONFIGURE= yes
USE_LANGUAGES= # source only
USE_TOOLS+= find sort tar
CHECK_INTERPRETER_SKIP+= share/ruy-source/*

do-install:
	${INSTALL_DATA_DIR} ${DESTDIR:Q}${PREFIX:Q}/share/ruy-source
	${TAR} -cf ${WRKDIR:Q}/ruy-source.tar -C ${WRKSRC:Q} .
	${TAR} -xf ${WRKDIR:Q}/ruy-source.tar -C ${DESTDIR:Q}${PREFIX:Q}/share/ruy-source

GENERATE_PLIST+= cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} share/ruy-source \( -type f -o -type l \) -print | ${SORT};
.include "../../mk/bsd.pkg.mk"
