# $NetBSD$

BUILDLINK_TREE+=	gala

.if !defined(GALA_BUILDLINK3_MK)
GALA_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.gala+=	gala>=9.0.0
BUILDLINK_PKGSRCDIR.gala?=	../../x11/gala

.include "../../wm/mutter/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-gala
