BUILDLINK_TREE+=	libserialport

.if !defined(LIBSERIALPORT_BUILDLINK3_MK)
LIBSERIALPORT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libserialport+=	libserialport>=0.1.2
BUILDLINK_PKGSRCDIR.libserialport?=	../../comms/libserialport

.endif

BUILDLINK_TREE+=	-libserialport
