# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	libid3tag-0.16.4
CATEGORIES=	audio
MASTER_SITES=	https://codeberg.org/tenacityteam/libid3tag/archive/
DISTFILES=	${PKGVERSION_NOREV}.tar.gz
DIST_SUBDIR=	${PKGBASE}
WRKSRC=		${WRKDIR}/libid3tag

HOMEPAGE=	https://codeberg.org/tenacityteam/libid3tag
COMMENT=	ID3 tag manipulation library for MP3 files
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=	c

CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
TOOL_DEPENDS+=	gperf-[0-9]*:../../devel/gperf

INSTALLATION_DIRS+=	share/licenses/${PKGBASE}
post-install:
	${INSTALL_DATA} ${WRKSRC}/COPYING ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/COPYING

.include "../../devel/cmake/build.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
