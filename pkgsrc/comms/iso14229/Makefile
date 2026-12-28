# Origin: EmberBSD (AI-assisted), upstream stable release.
DISTNAME=	iso14229-0.11.0
CATEGORIES=	comms
MASTER_SITES=	https://github.com/driftregion/iso14229/releases/download/0.11.0/
DISTFILES=	iso14229.zip
DIST_SUBDIR=	${DISTNAME}

WRKSRC=		${WRKDIR}/iso14229
HOMEPAGE=	https://github.com/driftregion/iso14229
COMMENT=	UDS client and server library for ISO 14229
LICENSE=	mit

USE_LANGUAGES=	c
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_INCLUDEDIR=include

pre-configure:
	${CP} ${FILESDIR}/CMakeLists.txt ${WRKSRC}/CMakeLists.txt
	${AWK} -v mode=header -f ${FILESDIR}/strip-embedded-isotp.awk ${WRKSRC}/iso14229.h > ${WRKSRC}/iso14229.h.new
	${MV} ${WRKSRC}/iso14229.h.new ${WRKSRC}/iso14229.h
	${AWK} -v mode=source -f ${FILESDIR}/strip-embedded-isotp.awk ${WRKSRC}/iso14229.c > ${WRKSRC}/iso14229.c.new
	${MV} ${WRKSRC}/iso14229.c.new ${WRKSRC}/iso14229.c

INSTALLATION_DIRS+=	share/licenses/${PKGBASE}
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/LICENSE

.include "../../comms/isotp-c/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
