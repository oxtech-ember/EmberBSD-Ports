# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	urdfdom-6.0.1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/urdfdom/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/urdfdom
COMMENT=	Parser and model libraries for the Unified Robot Description Format
LICENSE=	modified-bsd

USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++14
USE_TOOLS+=		printf
CMAKE_REQD+=		3.10
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib

BUILDLINK_API_DEPENDS.tinyxml2+=	tinyxml2>=11.0.0
INSTALLATION_DIRS+=	share/licenses/urdfdom
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/urdfdom/LICENSE
	${PRINTF} '%s\n' ${HOMEPAGE:Q} ${PKGVERSION_NOREV:Q} > ${WRKDIR}/SOURCE
	${INSTALL_DATA} ${WRKDIR}/SOURCE ${DESTDIR}${PREFIX}/share/licenses/urdfdom/SOURCE

.include "../../devel/cmake/build.mk"
.include "../../local-robotics/urdfdom_headers/buildlink3.mk"
.include "../../net/console_bridge/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
