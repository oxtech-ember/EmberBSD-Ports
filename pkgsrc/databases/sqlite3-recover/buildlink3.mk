# $NetBSD$

BUILDLINK_TREE+=	sqlite3-recover

.if !defined(SQLITE3_RECOVER_BUILDLINK3_MK)
SQLITE3_RECOVER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.sqlite3-recover+=	sqlite3-recover>=3.55.0
BUILDLINK_PKGSRCDIR.sqlite3-recover?=	../../databases/sqlite3-recover

.include "../../databases/sqlite3/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-sqlite3-recover
