# $NetBSD: Makefile,v 1.101 2026/09/02 19:02:57 wiz Exp $

DISTNAME=	veusz-4.2.1
WRKSRC=		${WRKDIR}/veusz-veusz-${PKGVERSION_NOREV}
CATEGORIES=	graphics
MASTER_SITES=	${MASTER_SITE_GITHUB:=veusz/}
GITHUB_TAG=	veusz-${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://veusz.github.io/
COMMENT=	Scientific plotting package
LICENSE=	gnu-gpl-v2

TOOL_DEPENDS+=	${PYPKGPREFIX}-sip6>=6.8:../../x11/py-sip6
DEPENDS+=	${PYPKGPREFIX}-qt6>=6.3:../../x11/py-qt6
DEPENDS+=	${PYPKGPREFIX}-numpy>=1.20:../../math/py-numpy

USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++17

# setup.py needs headers only. Keep NumPy and its BLAS provider on the target.
MAKE_ENV+=	NUMPY_INCLUDE_DIR=${BUILDLINK_DIR}/${PYSITELIB}/numpy/_core/include
MAKE_ENV+=	QMAKE_EXE=${QT6_QMAKE}
MAKE_ENV+=	EMBER_QT_PY_SIPDIR=${BUILDLINK_DIR}/${PYSITELIB}/PyQt6/bindings

REPLACE_PYTHON+=	examples/embedexample.py
REPLACE_PYTHON+=	veusz/veusz_listen.py
REPLACE_PYTHON+=	veusz/veusz_main.py

INSTALLATION_DIRS+=	share/applications
INSTALLATION_DIRS+=	share/icons/hicolor/128x128/apps
INSTALLATION_DIRS+=	share/icons/hicolor/16x16/apps
INSTALLATION_DIRS+=	share/icons/hicolor/32x32/apps
INSTALLATION_DIRS+=	share/icons/hicolor/48x48/apps
INSTALLATION_DIRS+=	share/icons/hicolor/64x64/apps
INSTALLATION_DIRS+=	share/icons/hicolor/scalable/apps
INSTALLATION_DIRS+=	share/metainfo share/mime/packages

do-test:
	${RUN} ${SETENV} ${MAKE_ENV} ${TOOL_PYTHONBIN} -BI ${FILESDIR}/test-sip.py ${WRKSRC}

post-install:
	${INSTALL_DATA} ${WRKSRC}/support/veusz.desktop \
		${DESTDIR}${PREFIX}/share/applications

	for s in 16 32 48 64 128; do \
		${INSTALL_DATA} ${WRKSRC}/icons/veusz_$${s}.png \
			${DESTDIR}${PREFIX}/share/icons/hicolor/$${s}x$${s}/apps/veusz.png; \
	done
	${INSTALL_DATA} ${WRKSRC}/icons/veusz.svg \
		${DESTDIR}${PREFIX}/share/icons/hicolor/scalable/apps/veusz.svg
	${INSTALL_DATA} ${WRKSRC}/support/veusz.xml \
		${DESTDIR}${PREFIX}/share/mime/packages
	${INSTALL_DATA} ${WRKSRC}/support/veusz.appdata.xml \
		${DESTDIR}${PREFIX}/share/metainfo

.include "../../databases/shared-mime-info/mimedb.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../lang/python/application.mk"
.include "../../lang/python/egg.mk"
.include "../../math/py-numpy/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../x11/py-qt6/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../mk/bsd.pkg.mk"
