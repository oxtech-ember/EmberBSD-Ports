# $NetBSD$

BUILDLINK_TREE+=	laz-perf

.if !defined(LAZ_PERF_BUILDLINK3_MK)
LAZ_PERF_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.laz-perf+=	laz-perf>=3.4.0
BUILDLINK_PKGSRCDIR.laz-perf?=	../../geography/laz-perf
.endif

BUILDLINK_TREE+=	-laz-perf
