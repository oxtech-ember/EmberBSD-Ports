BUILDLINK_TREE+=	dbcppp

.if !defined(DBCPPP_BUILDLINK3_MK)
DBCPPP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.dbcppp+=	dbcppp>=3.2.6
BUILDLINK_PKGSRCDIR.dbcppp?=	../../devel/dbcppp

.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/libxmlmm/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-dbcppp
