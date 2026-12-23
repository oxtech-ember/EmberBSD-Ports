BUILDLINK_TREE+=	py-shiboken6

.if !defined(PY_SHIBOKEN6_BUILDLINK3_MK)
PY_SHIBOKEN6_BUILDLINK3_MK:=
.include "../../lang/python/pyversion.mk"

BUILDLINK_API_DEPENDS.py-shiboken6+=	${PYPKGPREFIX}-shiboken6>=6.12.1
BUILDLINK_PKGSRCDIR.py-shiboken6?=	../../lang/py-shiboken6
BUILDLINK_INCDIRS.py-shiboken6+=	include
BUILDLINK_LIBDIRS.py-shiboken6+=	lib

# The installed CMake config checks these paths relative to its prefix.
BUILDLINK_FILES.py-shiboken6+=	${PYSITELIB}/shiboken6/*.so
BUILDLINK_FILES.py-shiboken6+=	${PYSITELIB}/shiboken6/*.py

.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../lang/python${_PYTHON_VERSION}/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-py-shiboken6
