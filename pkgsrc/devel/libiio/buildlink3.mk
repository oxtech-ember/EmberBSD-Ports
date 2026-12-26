# $NetBSD$
BUILDLINK_TREE+= libiio
.if !defined(LIBIIO_BUILDLINK3_MK)
LIBIIO_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.libiio+= libiio>=1.0.0
BUILDLINK_PKGSRCDIR.libiio?= ../../devel/libiio
# The wrapper can rewrite a library path to -liio and select ABI 1.
# Give the ELF linker the exact name for clients of the compatibility API.
LIBIIO_COMPAT_INCLUDE=	${BUILDLINK_DIR}/include/iio-compat-0
LIBIIO_COMPAT_LINK=	-Wl,-l:libiio.so.0

.include "../../devel/libusb1/buildlink3.mk"
.include "../../textproc/libxml2/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.endif
BUILDLINK_TREE+= -libiio
