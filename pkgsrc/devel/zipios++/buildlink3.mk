# $NetBSD$

BUILDLINK_TREE+=	zipios

.if !defined(ZIPIOS_BUILDLINK3_MK)
ZIPIOS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.zipios+=	zipios>=2.3.4
BUILDLINK_PKGSRCDIR.zipios?=	../../devel/zipios++
BUILDLINK_INCDIRS.zipios+=	include
BUILDLINK_LIBDIRS.zipios+=	lib
BUILDLINK_FILES.zipios+=	include/zipios/*.hpp
BUILDLINK_FILES.zipios+=	lib/libzipios.so*
BUILDLINK_FILES.zipios+=	share/cmake/ZipIos/ZipIosConfig.cmake

.endif # ZIPIOS_BUILDLINK3_MK

BUILDLINK_TREE+=	-zipios
