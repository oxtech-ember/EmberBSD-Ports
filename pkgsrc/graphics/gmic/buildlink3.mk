# $NetBSD$

BUILDLINK_TREE+=	gmic

.if !defined(GMIC_BUILDLINK3_MK)
GMIC_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.gmic+=	gmic>=4.1.1
BUILDLINK_PKGSRCDIR.gmic?=	../../graphics/gmic

.include "../../graphics/cimg/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-gmic
