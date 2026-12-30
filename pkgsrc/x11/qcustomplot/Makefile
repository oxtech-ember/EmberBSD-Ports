# $NetBSD$

DISTNAME=	qcustomplot-2.1.2
CATEGORIES=	x11 graphics
MASTER_SITES=	https://www.qcustomplot.com/release/${PKGVERSION_NOREV}/
DIST_SUBDIR=	${DISTNAME}
DISTFILES=	QCustomPlot-source.tar.gz
WRKSRC=		${WRKDIR}/qcustomplot-source

HOMEPAGE=	https://www.qcustomplot.com/
COMMENT=	Interactive plotting widget for Qt 6
LICENSE=	gnu-gpl-v3

USE_LANGUAGES=		c++
USE_CXX_FEATURES=	c++17

post-extract:
	${CP} ${FILESDIR}/CMakeLists.txt ${WRKSRC}/CMakeLists.txt

.include "../../devel/cmake/build.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
