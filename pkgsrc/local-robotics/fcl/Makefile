# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	fcl-0.7.0
CATEGORIES=	math
MASTER_SITES=	-https://codeload.github.com/flexible-collision-library/fcl/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/flexible-collision-library/fcl
COMMENT=	Flexible collision detection library
LICENSE=	modified-bsd

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
CMAKE_REQD+=	3.10
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DFCL_WITH_OCTOMAP=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_CXX_STANDARD=17
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_FULLY_DISCONNECTED=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_Doxygen=ON

INSTALLATION_DIRS+=	share/licenses/fcl
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/fcl/LICENSE

.include "../../devel/cmake/build.mk"
BUILDLINK_DEPMETHOD.eigen3=	full
.include "../../math/eigen3/buildlink3.mk"
.include "../../local-robotics/libccd/buildlink3.mk"
.include "../../local-robotics/octomap/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
