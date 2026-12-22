# $NetBSD$

BUILDLINK_TREE+=	libkdtree++

.if !defined(LIBKDTREE_BUILDLINK3_MK)
LIBKDTREE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libkdtree+++=	libkdtree++>=0.7.5
BUILDLINK_PKGSRCDIR.libkdtree++?=	../../devel/libkdtree++
BUILDLINK_INCDIRS.libkdtree+++=	include
BUILDLINK_FILES.libkdtree+++=	include/kdtree++/*.hpp

.endif # LIBKDTREE_BUILDLINK3_MK

BUILDLINK_TREE+=	-libkdtree++
