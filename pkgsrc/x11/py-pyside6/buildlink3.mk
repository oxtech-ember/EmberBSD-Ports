BUILDLINK_TREE+=	py-pyside6

.if !defined(PY_PYSIDE6_BUILDLINK3_MK)
PY_PYSIDE6_BUILDLINK3_MK:=
.include "../../lang/python/pyversion.mk"

BUILDLINK_API_DEPENDS.py-pyside6+=	${PYPKGPREFIX}-pyside6>=6.12.1
BUILDLINK_PKGSRCDIR.py-pyside6?=	../../x11/py-pyside6
BUILDLINK_INCDIRS.py-pyside6+=	include
BUILDLINK_LIBDIRS.py-pyside6+=	lib

# The installed CMake config checks these paths relative to its prefix.
BUILDLINK_FILES.py-pyside6+=	${PYSITELIB}/PySide6/*.so
BUILDLINK_FILES.py-pyside6+=	${PYSITELIB}/PySide6/*.py
BUILDLINK_FILES.py-pyside6+=	share/PySide6/glue/*.cpp
BUILDLINK_FILES.py-pyside6+=	share/PySide6/typesystems/*.xml
BUILDLINK_FILES.py-pyside6+=	share/PySide6/typesystems/*.h
BUILDLINK_FILES.py-pyside6+=	share/PySide6/typesystems/glue/*

.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../lang/py-shiboken6/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-py-pyside6
