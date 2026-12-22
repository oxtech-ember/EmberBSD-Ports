# $NetBSD$

DISTNAME=	verdict-1.4.5
CATEGORIES=	cad
MASTER_SITES=	${MASTER_SITE_GITHUB:=sandialabs/}
GITHUB_PROJECT=	verdict
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/sandialabs/verdict
COMMENT=	Mesh element quality metrics
LICENSE=	modified-bsd

USE_CXX_FEATURES=	c++11
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
USE_LANGUAGES=	c++

CMAKE_CONFIGURE_ARGS+=	-Dverdict_INSTALL_DOC_DIR:STRING=share/doc
CMAKE_CONFIGURE_ARGS+=	-DVERDICT_ENABLE_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DVERDICT_BUILD_DOC=OFF
CMAKE_CONFIGURE_ARGS+=	-DVERDICT_ENABLE_CUDA=OFF
CMAKE_CONFIGURE_ARGS+=	-DVERDICT_ENABLE_HIP=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=ON

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
