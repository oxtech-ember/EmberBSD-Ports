# $NetBSD$

DISTNAME=	pyqt6_webengine-6.140.1
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/pyqt6_webengine/qt6-webengine/}
CATEGORIES=	x11 python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/pyqt6_webengine/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.riverbankcomputing.com/software/pyqtwebengine/
COMMENT=	Python bindings for Qt6 WebEngine
LICENSE=	gnu-gpl-v3

TOOL_DEPENDS+=	${PYPKGPREFIX}-sip6>=6.17.3:../../x11/py-sip6
TOOL_DEPENDS+=	${PYPKGPREFIX}-qt-builder>=1.21.0:../../x11/py-qt-builder
DEPENDS+=	${PYPKGPREFIX}-qt6>=6.12.2:../../x11/py-qt6
DEPENDS+=	${PYPKGPREFIX}-sip-qt6>=13.13.2:../../x11/py-sip-qt6

USE_LANGUAGES=	c c++
USE_TOOLS+=	gmake pkg-config

# SIP's generated make must use target Qt metadata and the shared bulk jobserver.
pre-configure:
	${LN} -sf ${QT6_QMAKE} ${BUILDLINK_DIR}/bin/qmake

.include "../../mk/bsd.prefs.mk"

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
WHEEL_ARGS+=	-C=--build-dir=${WRKDIR}/sip-build

# These are SIP project settings, not sip-wheel command line options.
# Keep imports on the target PyQt6 bindings even on hosts with native PyQt.
post-extract:
	${PRINTF} '%s\n' \
	    'py-platform = "${OPSYS:tl}"' \
	    'py-major-version = ${PYVERSSUFFIX:R}' \
	    'py-minor-version = ${PYVERSSUFFIX:E}' \
	    'py-include-dir = "${BUILDLINK_DIR}/${PYINC}"' \
	    'py-pylib-dir = "${BUILDLINK_DIR}/lib"' \
	    'py-pylib-lib = "python${PYVERSSUFFIX}"' \
	    'py-pylib-shlib = "libpython${PYVERSSUFFIX}.so"' \
	    'sip-include-dirs = ["${BUILDLINK_DIR}/${PYSITELIB}/PyQt6/bindings"]' \
	    > ${WRKDIR}/target.toml
	${SED} '/^\[tool\.sip\.project\]$$/r ${WRKDIR}/target.toml' \
	    ${WRKSRC}/pyproject.toml > ${WRKDIR}/pyproject.toml
	${MV} ${WRKDIR}/pyproject.toml ${WRKSRC}/pyproject.toml
.endif

.include "../../x11/py-qt6/sip-make.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../x11/py-qt6/buildlink3.mk"
.include "../../lang/python/wheel.mk"
.include "../../www/qt6-qtwebengine/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
