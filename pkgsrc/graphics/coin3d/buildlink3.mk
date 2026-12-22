# $NetBSD$

BUILDLINK_TREE+=	coin3d

.if !defined(COIN3D_BUILDLINK3_MK)
COIN3D_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.coin3d+=	coin3d>=4.0.10
BUILDLINK_PKGSRCDIR.coin3d?=	../../graphics/coin3d

.include "../../graphics/MesaLib/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-coin3d
