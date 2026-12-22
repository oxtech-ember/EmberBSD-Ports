BUILDLINK_TREE+=	netgen

.if !defined(NETGEN_BUILDLINK3_MK)
NETGEN_BUILDLINK3_MK=

BUILDLINK_API_DEPENDS.netgen+=	netgen>=6.2.2608
BUILDLINK_PKGSRCDIR.netgen?=	../../math/netgen

.endif
BUILDLINK_TREE+=	-netgen
