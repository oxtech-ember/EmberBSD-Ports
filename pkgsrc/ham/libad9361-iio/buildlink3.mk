# $NetBSD$
BUILDLINK_TREE+=	libad9361-iio

.if !defined(LIBAD9361_IIO_BUILDLINK3_MK)
LIBAD9361_IIO_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libad9361-iio+=	libad9361-iio>=0.3
BUILDLINK_PKGSRCDIR.libad9361-iio?=	../../ham/libad9361-iio

.include "../../devel/libiio/buildlink3.mk"
.endif	# LIBAD9361_IIO_BUILDLINK3_MK

BUILDLINK_TREE+=	-libad9361-iio
