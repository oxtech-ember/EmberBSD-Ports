# $NetBSD: Makefile,v 1.14 2026/09/02 19:05:25 wiz Exp $

PKGREVISION=	13
.include "../../x11/qt6-qscintilla/Makefile.common"

PKGNAME=	${PYPKGPREFIX}-qt6-${DISTNAME:S/_src//:tl}
COMMENT=	QScintilla -- Python bindings

TOOL_DEPENDS+=	${PYPKGPREFIX}-sip6>=6.0.2:../../x11/py-sip6
TOOL_DEPENDS+=	${PYPKGPREFIX}-qt-builder>=1.6:../../x11/py-qt-builder
DEPENDS+=	${PYPKGPREFIX}-qt6-[0-9]*:../../x11/py-qt6

PYSETUPSUBDIR=	Python

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
MAKE_ENV+=	QSCI_TARGET_HEADER=${BUILDLINK_DIR}/qt6/include/Qsci/qsciglobal.h
MAKE_ENV+=	EMBER_QT_PYINC=${BUILDLINK_DIR}/${PYINC}
MAKE_ENV+=	EMBER_QT_PYLIB=${BUILDLINK_DIR}/lib
MAKE_ENV+=	EMBER_QT_PY_SIPDIR=${BUILDLINK_DIR}/${PYSITELIB}/PyQt6/bindings
.endif

WHEEL_NAME=	pyqt6_${DISTNAME:S/_src//:tl}

post-extract:
	cd ${WRKSRC}/${PYSETUPSUBDIR} && ${CP} pyproject-qt6.toml pyproject.toml

pre-configure:
	${LN} -sf ${QT6_QMAKE} ${BUILDLINK_DIR}/bin/qmake

.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "Darwin"
post-install:
	install_name_tool -id ${PREFIX}/${PYSITELIB}/PyQt6/Qsci.abi3.so \
	${DESTDIR}${PREFIX}/${PYSITELIB}/PyQt6/Qsci.abi3.so
.endif

.include "../../lang/python/wheel.mk"
BUILDLINK_API_DEPENDS.qt6-qscintilla+=	qt6-qscintilla>=${PKGVERSION_NOREV}
.include "../../x11/qt6-qscintilla/buildlink3.mk"
.include "../../x11/py-qt6/buildlink3.mk"
.if ${OPSYS} != "Darwin"
.include "../../graphics/MesaLib/buildlink3.mk"
.endif
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../mk/bsd.pkg.mk"
