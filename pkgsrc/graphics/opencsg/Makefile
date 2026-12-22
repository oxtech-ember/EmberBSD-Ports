# $NetBSD$
# Origin: pkgsrc graphics/opencsg. EmberBSD uses CMake and GLEW (AI-assisted).

DISTNAME=	OpenCSG-1.8.2
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	graphics
MASTER_SITES=	https://www.opencsg.org/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.opencsg.org/
COMMENT=	Image based CSG rendering library using OpenGL
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++11
CMAKE_CONFIGURE_ARGS+=	-DBUILD_EXAMPLE=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release

.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../graphics/glew/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
