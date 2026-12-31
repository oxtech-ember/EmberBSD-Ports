BUILDLINK_TREE+=	libsigrokdecode

.if !defined(LIBSIGROKDECODE_BUILDLINK3_MK)
LIBSIGROKDECODE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libsigrokdecode+=	libsigrokdecode>=0.5.3
BUILDLINK_PKGSRCDIR.libsigrokdecode?=	../../devel/libsigrokdecode

.include "../../devel/glib2/buildlink3.mk"
.include "../../lang/python315/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-libsigrokdecode
