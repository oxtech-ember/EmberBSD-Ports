BUILDLINK_TREE+=	libfstrcmp

.if !defined(LIBFSTRCMP_BUILDLINK3_MK)
LIBFSTRCMP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libfstrcmp+=	libfstrcmp>=0.7.D001
BUILDLINK_PKGSRCDIR.libfstrcmp?=	../../devel/fstrcmp

.endif

BUILDLINK_TREE+=	-libfstrcmp
