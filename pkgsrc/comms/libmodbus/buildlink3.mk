BUILDLINK_TREE+=	libmodbus

.if !defined(LIBMODBUS_BUILDLINK3_MK)
LIBMODBUS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libmodbus+=	libmodbus>=3.2.0
BUILDLINK_PKGSRCDIR.libmodbus?=	../../comms/libmodbus

.endif

BUILDLINK_TREE+=	-libmodbus
