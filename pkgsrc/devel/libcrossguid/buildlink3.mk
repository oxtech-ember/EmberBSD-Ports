BUILDLINK_TREE+=	libcrossguid

.if !defined(LIBCROSSGUID_BUILDLINK3_MK)
LIBCROSSGUID_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libcrossguid+=	libcrossguid>=0.2.2
BUILDLINK_PKGSRCDIR.libcrossguid?=	../../devel/libcrossguid

.endif

BUILDLINK_TREE+=	-libcrossguid
