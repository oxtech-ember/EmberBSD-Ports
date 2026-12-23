# $NetBSD$
BUILDLINK_TREE+=	rtree
.if !defined(RTREE_BUILDLINK3_MK)
RTREE_BUILDLINK3_MK:=
.include "../../cad/kicad10/version.mk"
BUILDLINK_DEPMETHOD.rtree?=	build
BUILDLINK_API_DEPENDS.rtree+=	rtree-${KICAD_VERSION}{,nb[0-9]*}
BUILDLINK_PKGSRCDIR.rtree?=	../../math/rtree
.endif
BUILDLINK_TREE+=	-rtree
