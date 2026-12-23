# $NetBSD$

DISTNAME=	smesh-9.16.0.0
CATEGORIES=	cad
MASTER_SITES=	https://github.com/trelau/SMESH/releases/download/v9.16.0.0/
DIST_SUBDIR=	smesh

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/trelau/SMESH
COMMENT=	Standalone SALOME mesh framework
LICENSE=	gnu-lgpl-v2.1

USE_CXX_FEATURES=	c++17
USE_LANGUAGES=		c c++

.include "../../mk/bsd.prefs.mk"

# ccache can pass buildlink headers relative to the CMake build directory.
CXXFLAGS+=	-fmacro-prefix-map=../../.buildlink=${PREFIX}
CXXFLAGS+=	-fmacro-prefix-map=${BUILDLINK_DIR}=${PREFIX}

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_PREFIX=${PREFIX}
CMAKE_CONFIGURE_ARGS+=	-DSMESH_BUILD_NETGENPLUGIN:BOOL=OFF

.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"

.include "../../cad/occt/buildlink3.mk"
BUILDLINK_API_DEPENDS.boost-headers+=	boost-headers>=1.93.0nb2
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../parallel/threadingbuildingblocks/buildlink3.mk"
.include "../../graphics/vtk/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
