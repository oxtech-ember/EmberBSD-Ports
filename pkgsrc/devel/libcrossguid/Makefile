DISTNAME=		crossguid-0.2.2
PKGNAME=		${DISTNAME:S/crossguid/libcrossguid/}
CATEGORIES=		devel
MASTER_SITES=		${MASTER_SITE_GITHUB:=graeme-hill/}
GITHUB_PROJECT=		crossguid
GITHUB_TAG=		v${PKGVERSION_NOREV}

MAINTAINER=		pkgsrc-users@NetBSD.org
HOMEPAGE=		https://github.com/graeme-hill/crossguid
COMMENT=		Cross-platform C++ GUID and UUID library
LICENSE=		mit

USE_LANGUAGES=		c c++
USE_CXX_FEATURES+=	c++17
CMAKE_CONFIGURE_ARGS+=	-DXG_TESTS=OFF -DBUILD_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
PATCH_STRIP=		-p1
INSTALLATION_DIRS+=	share/licenses/libcrossguid

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/libcrossguid/LICENSE

.include "../../devel/cmake/build.mk"
.include "../../devel/libuuid/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
