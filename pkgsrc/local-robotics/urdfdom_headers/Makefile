# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	urdfdom_headers-3.0.1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/urdfdom_headers/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/urdfdom_headers
COMMENT=	C++ headers for the Unified Robot Description Format
LICENSE=	modified-bsd

USE_LANGUAGES=		c c++
USE_TOOLS+=		printf
CMAKE_REQD+=		3.20
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib

INSTALLATION_DIRS+=	share/licenses/urdfdom_headers
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/urdfdom_headers/LICENSE
	${PRINTF} '%s\n' ${HOMEPAGE:Q} ${PKGVERSION_NOREV:Q} > ${WRKDIR}/SOURCE
	${INSTALL_DATA} ${WRKDIR}/SOURCE ${DESTDIR}${PREFIX}/share/licenses/urdfdom_headers/SOURCE

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
