# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	octomap-1.10.1
CATEGORIES=	math
MASTER_SITES=	-https://codeload.github.com/OctoMap/octomap/tar.gz/refs/tags/v${PKGVERSION_NOREV}

HOMEPAGE=	https://octomap.github.io/
COMMENT=	Probabilistic 3D occupancy mapping library
LICENSE=	modified-bsd

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++11
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_OCTOVIS_SUBPROJECT=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_DYNAMICETD3D_SUBPROJECT=ON

INSTALLATION_DIRS+=	share/licenses/octomap
post-install:
	${INSTALL_DATA} ${WRKSRC}/dynamicEDT3D/LICENSE.txt ${DESTDIR}${PREFIX}/share/licenses/octomap/LICENSE.dynamicEDT3D
	${INSTALL_DATA} ${WRKSRC}/octomap/LICENSE.txt ${DESTDIR}${PREFIX}/share/licenses/octomap/LICENSE
	${PRINTF} '%s\n' ${HOMEPAGE:Q} ${PKGVERSION_NOREV:Q} > ${WRKDIR}/SOURCE
	${INSTALL_DATA} ${WRKDIR}/SOURCE ${DESTDIR}${PREFIX}/share/licenses/octomap/SOURCE

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
