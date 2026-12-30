# $NetBSD$

DISTNAME=	qhexedit2-0.9.0
CATEGORIES=	x11
MASTER_SITES=	${MASTER_SITE_GITHUB:=Simsys/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/Simsys/qhexedit2/
COMMENT=	Hexadecimal editor widget for Qt 6
LICENSE=	gnu-lgpl-v2.1

USE_LANGUAGES=		c++
USE_CXX_FEATURES=	c++17

post-extract:
	${CP} ${FILESDIR}/CMakeLists.txt ${WRKSRC}/CMakeLists.txt

.include "../../devel/cmake/build.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
