BUILDLINK_TREE+=	isotp-c

.if !defined(ISOTP_C_BUILDLINK3_MK)
ISOTP_C_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.isotp-c+=	isotp-c>=1.9.6
BUILDLINK_PKGSRCDIR.isotp-c?=	../../comms/isotp-c

.endif

BUILDLINK_TREE+=	-isotp-c
