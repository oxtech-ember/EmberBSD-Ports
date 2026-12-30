# $NetBSD: Makefile,v 1.56 2026/09/18 16:39:11 gdt Exp $

DISTNAME=	geos-3.15.1
EXTRACT_SUFX=	.tar.bz2
CATEGORIES=	geography
MASTER_SITES=	https://download.osgeo.org/geos/

MAINTAINER=	gdt@NetBSD.org
HOMEPAGE=	https://libgeos.org/
COMMENT=	C++ port of the Java Topology Suite (JTS)
LICENSE=	gnu-lgpl-v2.1

USE_LANGUAGES=		c c++
# CMakeLists.txt requires C++17.  The code also uses filesystem, which
# unsurprisingly is not documented because filesystem is part of
# C++17, and it's only pkgsrc that considers it separate.
USE_CXX_FEATURES+=	c++17 filesystem

CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF

# Both C and C++ library symlinks are determined by the release.
GENERATE_PLIST+=	${SED} -n 's|^${PREFIX}/||p' \
			${WRKSRC}/${CMAKE_BUILD_DIR}/install_manifest.txt | ${SORT} -u;

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
