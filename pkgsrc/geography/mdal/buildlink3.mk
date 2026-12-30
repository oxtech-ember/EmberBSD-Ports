# $NetBSD$

BUILDLINK_TREE+=	mdal

.if !defined(MDAL_BUILDLINK3_MK)
MDAL_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.mdal+=	mdal>=1.3.3
BUILDLINK_PKGSRCDIR.mdal?=	../../geography/mdal
.endif

BUILDLINK_TREE+=	-mdal
