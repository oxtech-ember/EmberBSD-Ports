BUILDLINK_TREE+=	libid3tag

.if !defined(LIBID3TAG_BUILDLINK3_MK)
LIBID3TAG_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libid3tag+=	libid3tag>=0.16.4
BUILDLINK_PKGSRCDIR.libid3tag?=	../../audio/libid3tag

.include "../../devel/zlib/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-libid3tag
