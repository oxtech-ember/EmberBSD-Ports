# $NetBSD: Makefile,v 1.69 2026/09/02 19:02:26 wiz Exp $
#

GITHUB_PROJECT=	gpsbabel
VERSION=	1.9.0
GH_VERSION=	1_9_0
GITHUB_TAG=	refs/tags/gpsbabel_${GH_VERSION}
DISTNAME=	gpsbabel_${GH_VERSION}
PKGNAME=	gpsbabel-${VERSION}
PKGREVISION=	12
CATEGORIES=	geography
MASTER_SITES=	${MASTER_SITE_GITHUB:=GPSBabel/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.gpsbabel.org/
#HOMEPAGE=	https://github.com/gpsbabel/gpsbabel
COMMENT=	Utility to convert and fetch GPS related data
LICENSE=	gnu-gpl-v2

WRKSRC=		${WRKDIR}/${GITHUB_PROJECT}-${DISTNAME}

USE_LANGUAGES+=		c c++
USE_CXX_FEATURES+=	c++17
USE_TOOLS+=		pkg-config

INSTALLATION_DIRS+=	bin
do-install:
	${INSTALL_PROGRAM} ${WRKSRC}/${CMAKE_BUILD_DIR}/gpsbabel ${DESTDIR}${PREFIX}/bin

.include "../../devel/cmake/build.mk"

.include "../../devel/libusb1/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../textproc/expat/buildlink3.mk"
.include "../../devel/qt6-qt5compat/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtserialport/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=	-DGPSBABEL_MAPPREVIEW=OFF

.include "../../mk/bsd.pkg.mk"
