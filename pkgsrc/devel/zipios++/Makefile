# $NetBSD$

DISTNAME=	Zipios-2.3.4
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=Zipios/}
GITHUB_PROJECT=	Zipios
GITHUB_TAG=	${PKGVERSION_NOREV}
DIST_SUBDIR=	zipios

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/Zipios/Zipios
COMMENT=	C++ library for reading and writing ZIP archives
LICENSE=	gnu-lgpl-v2.1

USE_LANGUAGES=	c c++
CMAKE_CONFIGURE_ARGS+=	-DBUILD_DOCUMENTATION:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_ZIPIOS_TESTS:BOOL=OFF

INSTALLATION_DIRS+=	share/licenses/zipios

post-install:
	${INSTALL_DATA} ${WRKSRC}/COPYING ${DESTDIR}${PREFIX}/share/licenses/zipios

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
