# $NetBSD: buildlink3.mk,v 1.4 2023/08/14 05:24:50 wiz Exp $

BUILDLINK_TREE+=	volk

.if !defined(VOLK_BUILDLINK3_MK)
VOLK_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.volk+=	volk>=2.3.0
BUILDLINK_ABI_DEPENDS.volk+=	volk>=2.5.2nb1
BUILDLINK_PKGSRCDIR.volk?=	../../math/volk

.include "../../textproc/fmtlib/buildlink3.mk"
.endif	# VOLK_BUILDLINK3_MK

BUILDLINK_TREE+=	-volk
