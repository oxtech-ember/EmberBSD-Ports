# $NetBSD$

BUILDLINK_TREE+=	py-qt6

.if !defined(PY_QT6_BUILDLINK3_MK)
PY_QT6_BUILDLINK3_MK:=

.include "../../lang/python/pyversion.mk"
BUILDLINK_API_DEPENDS.py-qt6+=	${PYPKGPREFIX}-qt6>=6.12
BUILDLINK_PKGSRCDIR.py-qt6?=	../../x11/py-qt6
BUILDLINK_FILES.py-qt6+=	${PYSITELIB}/PyQt6/bindings/*/*
BUILDLINK_FILES.py-qt6+=	${PYSITELIB}/[Pp]y[Qq]t6-*.dist-info/METADATA
.endif

BUILDLINK_TREE+=	-py-qt6
