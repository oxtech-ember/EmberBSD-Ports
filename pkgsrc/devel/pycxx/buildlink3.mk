# $NetBSD$

BUILDLINK_TREE+=	pycxx

.if !defined(PYCXX_BUILDLINK3_MK)
PYCXX_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.pycxx+=	pycxx>=7.2.0
BUILDLINK_PKGSRCDIR.pycxx?=	../../devel/pycxx
BUILDLINK_INCDIRS.pycxx+=	include
BUILDLINK_FILES.pycxx+=	include/CXX/*.hxx
BUILDLINK_FILES.pycxx+=	include/CXX/WrapPython.h
BUILDLINK_FILES.pycxx+=	include/CXX/Python3/*.hxx
BUILDLINK_FILES.pycxx+=	lib/PyCXX/src/*
BUILDLINK_FILES.pycxx+=	lib/pkgconfig/PyCXX.pc

.endif # PYCXX_BUILDLINK3_MK

BUILDLINK_TREE+=	-pycxx
