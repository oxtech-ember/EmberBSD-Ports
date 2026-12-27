# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	pinocchio-4.2.0
CATEGORIES=	math
MASTER_SITES=	-https://codeload.github.com/stack-of-tasks/pinocchio/tar.gz/refs/tags/v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/stack-of-tasks/pinocchio
COMMENT=	Rigid body dynamics and analytical derivatives library
LICENSE=	2-clause-bsd

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
CMAKE_REQD+=	3.22
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DBUILD_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_UTILS=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_PYTHON_INTERFACE=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_WITH_URDF_SUPPORT=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_CXX_STANDARD=17
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_FULLY_DISCONNECTED=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_Doxygen=ON
CMAKE_CONFIGURE_ARGS+=	-DBUILD_WITH_COLLISION_SUPPORT=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_WITH_OPENMP_SUPPORT=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_WITH_COMMIT_VERSION=OFF

INSTALLATION_DIRS+=	share/licenses/pinocchio
post-install:
	# Keep the shared JRL module reachable after the sysroot moves.
	${LN} -sf ../../../share/cmake/jrl-cmakemodules/cxx-standard.cmake \
		${DESTDIR}${PREFIX}/lib/cmake/pinocchio/cxx-standard.cmake
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/pinocchio/LICENSE

.include "../../devel/cmake/build.mk"
BUILDLINK_DEPMETHOD.eigen3=	full
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../local-robotics/urdfdom_headers/buildlink3.mk"
.include "../../local-robotics/urdfdom/buildlink3.mk"
.include "../../local-robotics/jrl-cmakemodules/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
