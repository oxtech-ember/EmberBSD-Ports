# $NetBSD: buildlink3.mk,v 1.2 2023/11/07 17:56:55 nros Exp $

BUILDLINK_TREE+=	ptex

.if !defined(PTEX_BUILDLINK3_MK)
PTEX_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ptex+=	ptex>=2.5.4
BUILDLINK_ABI_DEPENDS.ptex+=	ptex>=2.5.4
BUILDLINK_PKGSRCDIR.ptex?=	../../graphics/ptex

.include "../../devel/libdeflate/buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.endif	# PTEX_BUILDLINK3_MK

BUILDLINK_TREE+=	-ptex
