# $NetBSD$
# Origin: EmberBSD (AI-assisted), based on NetBSD pkgsrc.

DISTNAME=	Sigil-2.8.7
CATEGORIES=	editors
MASTER_SITES=	${MASTER_SITE_GITHUB:=Sigil-Ebook/}
GITHUB_PROJECT=	Sigil
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://sigil-ebook.com/
COMMENT=	Multi-platform ePub editor
LICENSE=	gnu-gpl-v3

DEPENDS+=	${PYPKGPREFIX}-dulwich-[0-9]*:../../devel/py-dulwich
DEPENDS+=	${PYPKGPREFIX}-css-parser-[0-9]*:../../textproc/py-css-parser
DEPENDS+=	${PYPKGPREFIX}-Unidecode-[0-9]*:../../textproc/py-Unidecode
DEPENDS+=	${PYPKGPREFIX}-lxml-[0-9]*:../../textproc/py-lxml

PYTHON_VERSIONS_ACCEPTED=	315
REPLACE_PYTHON+=	src/Resource_Files/*/*/*/*.py
REPLACE_PYTHON+=	src/Resource_Files/*/*/*.py
REPLACE_PYTHON+=	src/Resource_Files/*/*.py

USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config
USE_CXX_FEATURES+=	c++17

CMAKE_CONFIGURE_ARGS+=	-DUSE_SYSTEM_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DSYSTEM_LIBS_REQUIRED=ON
CMAKE_CONFIGURE_ARGS+=	-DDISABLE_UPDATE_CHECK=1
CMAKE_CONFIGURE_ARGS+=	-DPKG_SYSTEM_PYTHON=0
CMAKE_CONFIGURE_ARGS+=	-DPython3_EXECUTABLE=${TOOL_PYTHONBIN:Q}
CMAKE_CONFIGURE_ARGS+=	-DSIGIL_TARGET_PYTHON=${PYTHONBIN:Q}
CMAKE_CONFIGURE_ARGS+=	-DPython3_LIBRARY=${BUILDLINK_DIR:Q}/lib/libpython${PYVERSSUFFIX}.so
CMAKE_CONFIGURE_ARGS+=	-DPython3_INCLUDE_DIR=${BUILDLINK_DIR:Q}/${PYINC}
CMAKE_CONFIGURE_ARGS+=	-DUSE_SYSTEM_GUMBO=ON
CMAKE_CONFIGURE_ARGS+=	-DGUMBO_LIBRARIES=sigilgumbo
CMAKE_CONFIGURE_ARGS+=	-DGUMBO_INCLUDE_DIRS=${BUILDLINK_DIR:Q}/include/sigil-gumbo
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5

.include "../../devel/cmake/build.mk"
.include "../../archivers/minizip-ng/buildlink3.mk"
.include "../../devel/pcre2/buildlink3.mk"
.include "../../devel/qt6-qttools/host-tools.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../lang/python/pyversion.mk"
.include "../../lang/python/application.mk"
.include "../../textproc/hunspell/buildlink3.mk"
.include "../../www/qt6-qtwebengine/buildlink3.mk"
.include "../../www/sigil-gumbo/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../mk/bsd.pkg.mk"
