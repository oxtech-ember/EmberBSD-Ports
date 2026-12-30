# $NetBSD$

BUILDLINK_TREE+=	cimg

.if !defined(CIMG_BUILDLINK3_MK)
CIMG_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.cimg+=	cimg>=4.1.1
BUILDLINK_PKGSRCDIR.cimg?=	../../graphics/cimg
BUILDLINK_DEPMETHOD.cimg?=	build
.endif

BUILDLINK_TREE+=	-cimg
