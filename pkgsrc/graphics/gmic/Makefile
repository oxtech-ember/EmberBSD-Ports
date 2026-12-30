# $NetBSD: Makefile,v 1.86 2026/09/02 19:02:38 wiz Exp $

DISTNAME=	gmic_4.1.1
PKGNAME=	${DISTNAME:S/_/-/}
CATEGORIES=	graphics
MASTER_SITES=	https://gmic.eu/files/source/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://gmic.eu/
COMMENT=	Image processing language, command-line interpreter and shared library
LICENSE=	cecill-2.1 AND cecill-c-v1

WRKSRC=			${WRKDIR}/${PKGNAME_NOREV}
USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++17
USE_TOOLS+=		pkg-config

# Compile the interpreter once. Upstream generates its manual by running
# the target CLI, so install the release manual instead.
CMAKE_CONFIGURE_ARGS+=	-DUSE_SYSTEM_CIMG=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DYNAMIC_LINKING=ON
CMAKE_CONFIGURE_ARGS+=	-DBUILD_LIB_STATIC=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_MAN=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_BASH_COMPLETION=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_FFMPEG=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GRAPHICSMAGICK=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_OPENMP=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_OpenMP=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_X=OFF
CMAKE_CONFIGURE_ARGS+=	-DCUSTOM_CFLAGS=ON

MANCOMPRESSED=		yes
INSTALLATION_DIRS+=	${PKGMANDIR}/man1

post-extract:
	${RM} -f ${WRKSRC}/src/CImg.h
	${TEST} -s ${WRKSRC}/src/gmic_stdlib_community.h

post-install:
	${INSTALL_MAN} ${WRKSRC}/man/gmic.1.gz ${DESTDIR}${PREFIX}/${PKGMANDIR}/man1/

.include "../../devel/cmake/build.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../graphics/cimg/buildlink3.mk"
.include "../../graphics/openexr/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
.include "../../math/fftw/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
