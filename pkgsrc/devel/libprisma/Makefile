# $NetBSD$
DISTNAME=	libprisma-94640c63c20eacdf70e37e23198d9ab53c802ebd
PKGNAME=	libprisma-0.0.20261031
CATEGORIES=	devel
MASTER_SITES=	-https://github.com/desktop-app/libprisma/archive/94640c63c20eacdf70e37e23198d9ab53c802ebd.tar.gz

HOMEPAGE=	https://github.com/desktop-app/libprisma/
COMMENT=	C++ syntax highlighting library with Prism grammars
LICENSE=	mit

USE_LANGUAGES=		c++
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POSITION_INDEPENDENT_CODE=ON
# Match the Boost.Regex interface used by Desktop App Toolkit.
CXXFLAGS+=		-DBOOST_NO_INTRINSIC_WCHAR_T -DBOOST_REGEX_NO_W32
# Boost.Regex 1.76 and later use headers. The CMake target ships with boost-libs.
BUILDLINK_DEPMETHOD.boost-libs=	build
INSTALLATION_DIRS+=	share/licenses/libprisma

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/libprisma/

.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
