# $NetBSD$
# Origin: EmberBSD (AI-assisted), based on NetBSD pkgsrc.

DISTNAME=	recoll-1.46.3
CATEGORIES=	sysutils
MASTER_SITES=	https://www.recoll.org/

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.recoll.org/
COMMENT=	Full text desktop search engine
LICENSE=	gnu-gpl-v2

USE_LANGUAGES=	c c++
PYTHON_VERSIONS_ACCEPTED=	315
USE_TOOLS+=	gmake pkg-config perl:run

MESON_ARGS+=	-Dwebengine=true
MESON_ARGS+=	-Dwebkit=false
MESON_ARGS+=	-Dwebpreview=true
MESON_ARGS+=	-Drecollq=true
MESON_ARGS+=	-Dx11mon=false
MESON_ARGS+=	-Dinotify=false
MESON_ARGS+=	-Dsystemd=false
MESON_ARGS+=	-Dsemantic=false
MESON_ARGS+=	-Daspell=false
MESON_ARGS+=	-Dpython-module=false
MESON_ARGS+=	-Dpython-chm=false
MESON_ARGS+=	-Dpython-aspell=false
MESON_ARGS+=	-Dlibmagic=false
MESON_ARGS+=	-Dsimdutf=false

MAKE_ENV+=	QMAKE=${QT6_QMAKE:Q}
MAKE_ENV+=	MAKE=${TOOLS_PATH.gmake:Q} RECOLL_JOBS=${MAKE_JOBS:U1}

REPLACE_PERL+=		filters/rclimg
REPLACE_PYTHON+=	filters/*.py
REPLACE_PYTHON+=	filters/*/*.py
REPLACE_PYTHON+=	filters/*/*/*.py

.include "../../devel/meson/build.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../lang/python/application.mk"
.include "../../lang/python/extension.mk"
.include "../../textproc/libxml2/buildlink3.mk"
.include "../../textproc/libxslt/buildlink3.mk"
.include "../../textproc/xapian/buildlink3.mk"
.include "../../www/qt6-qtwebengine/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../mk/bsd.pkg.mk"
