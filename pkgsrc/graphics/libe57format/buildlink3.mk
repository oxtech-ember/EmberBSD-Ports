BUILDLINK_TREE+=	libe57format

.if !defined(LIBE57FORMAT_BUILDLINK3_MK)
LIBE57FORMAT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libe57format+=	libe57format>=3.5.0
BUILDLINK_ABI_DEPENDS.libe57format+=	libe57format>=3.5.0
BUILDLINK_PKGSRCDIR.libe57format?=	../../graphics/libe57format
BUILDLINK_FILES.libe57format+=	include/E57Format/*
BUILDLINK_FILES.libe57format+=	lib/libE57Format.so*
BUILDLINK_FILES.libe57format+=	lib/cmake/e57format/*

.include "../../textproc/xerces-c/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-libe57format
