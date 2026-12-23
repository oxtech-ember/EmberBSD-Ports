# $NetBSD$

DISTNAME=	ceres-solver-2.2.0
CATEGORIES=	math
MASTER_SITES=	${MASTER_SITE_GITHUB:=ceres-solver/}
GITHUB_PROJECT=	ceres-solver
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://ceres-solver.org/
COMMENT=	Nonlinear least squares and general optimization library
LICENSE=	modified-bsd

USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++17

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DBUILD_BENCHMARKS=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_CUDA=OFF
CMAKE_CONFIGURE_ARGS+=	-DSUITESPARSE=OFF
CMAKE_CONFIGURE_ARGS+=	-DLAPACK=OFF
CMAKE_CONFIGURE_ARGS+=	-DEIGENSPARSE=ON
CMAKE_CONFIGURE_ARGS+=	-DGFLAGS=ON
CMAKE_CONFIGURE_ARGS+=	-DMINIGLOG=OFF

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../devel/gflags/buildlink3.mk"
.include "../../devel/google-glog/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
