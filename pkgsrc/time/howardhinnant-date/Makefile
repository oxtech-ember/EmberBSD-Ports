# $NetBSD$

DISTNAME=	date-3.0.6
PKGNAME=	howardhinnant-${DISTNAME}
CATEGORIES=	time
MASTER_SITES=	${MASTER_SITE_GITHUB:=HowardHinnant/}
GITHUB_PROJECT=	date
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/HowardHinnant/date
COMMENT=	C++ date and time library by Howard Hinnant
LICENSE=	mit

USE_LANGUAGES=		c c++

# date is a header-only library. Do not build the optional timezone library.
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TZ_LIB=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DATE_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DATE_INSTALL=ON

INSTALLATION_DIRS+=	share/licenses/howardhinnant-date

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE.txt \
		${DESTDIR}${PREFIX}/share/licenses/howardhinnant-date/LICENSE.txt

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
