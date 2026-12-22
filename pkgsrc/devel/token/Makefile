# $NetBSD$

DISTNAME=	token-24.09
CATEGORIES=	devel
DISTFILES=	${DISTNAME}.tar.gz
SITES.${DISTFILES}=	-https://gitlab.kitware.com/api/v4/projects/utils%2Ftoken/repository/archive.tar.gz?sha=24.09

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://gitlab.kitware.com/utils/token
COMMENT=	Kitware interned string and type token library
LICENSE=	modified-bsd
LICENSE_FILE=	${WRKSRC}/license.md

WRKSRC=	${WRKDIR}/token-24.09-614a4cdffff45e01efb433c5a35d75f313b3006a

USE_LANGUAGES=	c++
USE_CXX_FEATURES=	c++11
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-Dtoken_ENABLE_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-Dtoken_ENABLE_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-Dtoken_RELOCATABLE_INSTALL=ON

INSTALLATION_DIRS=	share/licenses/${PKGBASE}

post-install:
	${INSTALL_DATA} ${WRKSRC}/license.md ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/license.md

.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../mk/bsd.pkg.mk"
