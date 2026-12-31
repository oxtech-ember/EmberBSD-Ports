# $NetBSD: Makefile,v 1.41 2026/09/02 19:02:34 wiz Exp $

DISTNAME=	Drawpile-2.3.1
PKGNAME=	${DISTNAME:tl}
CATEGORIES=	graphics
MASTER_SITES=	${MASTER_SITE_GITHUB:=drawpile/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://drawpile.net/
COMMENT=	Collaborative drawing program
LICENSE=	gnu-gpl-v3

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../devel/qt6-qttools/host-tools.mk"
CMAKE_CONFIGURE_ARGS+=	-Dlconvert:FILEPATH=${QT_HOST_PATH}/bin/lconvert
.else
TOOL_DEPENDS+=	qt6-qttools-[0-9]*:../../devel/qt6-qttools
CMAKE_CONFIGURE_ARGS+=	-Dlconvert:FILEPATH=${PREFIX}/qt6/bin/lconvert
.endif

USE_TOOLS+=	gmake pkg-config
USE_LANGUAGES=	c c++

# libc++ NetBSD locale wrappers require the same extension declarations.
CXXFLAGS.NetBSD+=	-D_NETBSD_SOURCE

LDFLAGS.SunOS+=	-lsocket

CMAKE_CONFIGURE_ARGS+=	-DSERVER=ON -DINITSYS:STRING=
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5
CMAKE_CONFIGURE_ARGS+=	-DQT_VERSION=6
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DAUDIO_IMPL=QT

.include "../../devel/cmake/build.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../databases/sqlite3-recover/buildlink3.mk"
.include "../../devel/uthash/buildlink3.mk"
.include "../../textproc/parson/buildlink3.mk"
.include "../../archivers/libzip/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../graphics/giflib/buildlink3.mk"
.include "../../graphics/libwebp/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../graphics/qt6-qt-color-widgets/buildlink3.mk"
.include "../../multimedia/libvpx/buildlink3.mk"
.include "../../net/miniupnpc/buildlink3.mk"
.include "../../net/qt6-qtwebsockets/buildlink3.mk"
.include "../../security/libsodium/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../www/libmicrohttpd/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
