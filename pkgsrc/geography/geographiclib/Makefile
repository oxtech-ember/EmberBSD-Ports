# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	GeographicLib-2.8
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	geography
MASTER_SITES=	https://downloads.sourceforge.net/project/geographiclib/distrib-C++/
DIST_SUBDIR=	geographiclib

HOMEPAGE=	https://geographiclib.sourceforge.io/
COMMENT=	C++ library for geodesic and geodetic calculations
LICENSE=	mit

USE_LANGUAGES=	c c++

CMAKE_CONFIGURE_ARGS+=	-DGEOGRAPHICLIB_BUILD_STANDALONE:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DBUILD_BOTH_LIBS:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DGEOGRAPHICLIB_DATA:PATH=${PREFIX}/share/GeographicLib

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
INSTALLATION_DIRS+=	share/licenses/geographiclib

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE.txt ${DESTDIR}${PREFIX}/share/licenses/geographiclib/LICENSE.txt

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
