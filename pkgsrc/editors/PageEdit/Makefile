# $NetBSD$
# Origin: EmberBSD (AI-assisted).

DISTNAME=	PageEdit-2.7.6
CATEGORIES=	editors
MASTER_SITES=	${MASTER_SITE_GITHUB:=Sigil-Ebook/}
GITHUB_PROJECT=	PageEdit
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/Sigil-Ebook/PageEdit/
COMMENT=	XHTML visual editor for ePub books
LICENSE=	gnu-gpl-v3

USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config
USE_CXX_FEATURES+=	c++17

# qwebengine_convert_dict is a target executable; the package is cross-built.
# Use system dictionaries and keep target builds from trying to execute it.
CMAKE_CONFIGURE_ARGS+=	-DINSTALL_BUNDLED_DICTS=0

.include "../../devel/cmake/build.mk"
.include "../../devel/qt6-qttools/host-tools.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../www/sigil-gumbo/buildlink3.mk"
.include "../../www/qt6-qtwebengine/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
