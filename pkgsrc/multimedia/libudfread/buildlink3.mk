# $NetBSD$

BUILDLINK_TREE+=	libudfread

.if !defined(LIBUDFREAD_BUILDLINK3_MK)
LIBUDFREAD_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libudfread+=	libudfread>=1.2.0
BUILDLINK_PKGSRCDIR.libudfread?=	../../multimedia/libudfread
.endif

BUILDLINK_TREE+=	-libudfread
