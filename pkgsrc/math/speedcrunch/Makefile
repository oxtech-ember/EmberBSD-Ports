DISTNAME=	speedcrunch-1.2.0
CATEGORIES=	math
MASTER_SITES=	${MASTER_SITE_GITHUB:=heldercorreia/}
GITHUB_PROJECT=	speedcrunch
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.speedcrunch.org/
COMMENT=	High-precision scientific calculator
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
CMAKE_GENERATOR=	ninja
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING=OFF

USE_TOOLS+=		pkg-config
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../devel/qt6-qttools/host-tools.mk"
BUILDLINK_API_DEPENDS.qt6-qttools+=	qt6-qttools>=${QTVERSION}nb${QTTOOLS_CROSS_REVISION}
.endif

.include "../../devel/cmake/build.mk"
.include "../../x11/libxcb/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../mk/bsd.pkg.mk"
