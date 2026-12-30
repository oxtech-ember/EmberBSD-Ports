# $NetBSD: Makefile,v 1.81 2026/09/02 19:01:19 wiz Exp $

DISTNAME=	sqlitebrowser-3.13.1
PKGREVISION=	11
CATEGORIES=	databases x11
MASTER_SITES=	${MASTER_SITE_GITHUB:=sqlitebrowser/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
COMMENT=	Qt lightweight GUI editor/viewer for SQLite Databases
HOMEPAGE=	https://sqlitebrowser.org/
LICENSE=	mpl-2.0 OR gnu-gpl-v3

USE_CXX_FEATURES=	c++17
USE_LANGUAGES=		c c++

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5
# All three widgets and the JSON headers are provided by Ports.
SUBST_CLASSES+=		json
SUBST_STAGE.json=	pre-configure
SUBST_FILES.json=	src/*.cpp src/*.h
SUBST_SED.json=		-e 's|<json.hpp>|<nlohmann/json.hpp>|'


.include "../../databases/sqlite3/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../x11/qcustomplot/buildlink3.mk"
.include "../../x11/qhexedit2/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qscintilla/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
