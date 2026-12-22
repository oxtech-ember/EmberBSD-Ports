# $NetBSD$

DISTNAME=	scnlib-4.0.1
CATEGORIES=	textproc devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=eliaskosunen/}
GITHUB_PROJECT=	scnlib
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.scnlib.dev/
COMMENT=	scanf for modern C++
LICENSE=	apache-2.0

USE_CXX_FEATURES=	c++17
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
USE_LANGUAGES=	c++

CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DSCN_INSTALL=ON
CMAKE_CONFIGURE_ARGS+=	-DSCN_DOCS=OFF
CMAKE_CONFIGURE_ARGS+=	-DSCN_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DSCN_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DSCN_BENCHMARKS=OFF
CMAKE_CONFIGURE_ARGS+=	-DSCN_USE_EXTERNAL_FAST_FLOAT=ON
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON

.include "../../math/fast_float/buildlink3.mk"
.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
