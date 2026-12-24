# $NetBSD: Makefile,v 1.23 2025/03/31 09:42:35 adam Exp $

DISTNAME=	snappy-1.3.1
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=google/}
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	agc@NetBSD.org
HOMEPAGE=	https://google.github.io/snappy/
COMMENT=	General purpose data compression library
LICENSE=	apache-2.0

USE_LANGUAGES=	c c++
PLIST_SUBST+=	SNAPPY_VERSION=${PKGVERSION_NOREV}

CMAKE_CONFIGURE_ARGS+=	-DSNAPPY_BUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DSNAPPY_BUILD_BENCHMARKS=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON

post-install:
	${SED} -e 's,@PREFIX@,${PREFIX},g' -e 's,@VERSION@,${PKGVERSION_NOREV},g' \
	    ${FILESDIR}/snappy.pc.in > ${WRKDIR}/snappy.pc
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/lib/pkgconfig
	${INSTALL_DATA} ${WRKDIR}/snappy.pc ${DESTDIR}${PREFIX}/lib/pkgconfig/snappy.pc

.include "../../archivers/lzo/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	2	# Record the base libc SONAME.
.endif

# Reissue the netbsd-11 amd64 package without the 11.99.11 label.
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	3 # base: EmberBSD 11.2
.endif

.include "../../mk/bsd.pkg.mk"
