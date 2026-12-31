# $NetBSD$

BUILDLINK_TREE+=	py-qt6-qscintilla

.if !defined(PY_QT6_QSCINTILLA_BUILDLINK3_MK)
PY_QT6_QSCINTILLA_BUILDLINK3_MK:=

.include "../../lang/python/pyversion.mk"
BUILDLINK_API_DEPENDS.py-qt6-qscintilla+=	${PYPKGPREFIX}-qt6-qscintilla>=2.14
BUILDLINK_PKGSRCDIR.py-qt6-qscintilla?=	../../x11/py-qt6-qscintilla
BUILDLINK_FILES.py-qt6-qscintilla+=	${PYSITELIB}/PyQt6/bindings/Qsci/*
BUILDLINK_FILES.py-qt6-qscintilla+=	${PYSITELIB}/pyqt6_qscintilla-*.dist-info/METADATA

.include "../../x11/py-qt6/buildlink3.mk"
.include "../../x11/qt6-qscintilla/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-py-qt6-qscintilla
