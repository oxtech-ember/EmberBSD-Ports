# $NetBSD$

BUILDLINK_TREE+=	libphonenumber

.if !defined(LIBPHONENUMBER_BUILDLINK3_MK)
LIBPHONENUMBER_BUILDLINK3_MK:=

.include "../../mk/bsd.fast.prefs.mk"

BUILDLINK_API_DEPENDS.libphonenumber+=	libphonenumber>=8.13.55
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
BUILDLINK_ABI_DEPENDS.libphonenumber+=	libphonenumber>=9.0.44nb1
.else
BUILDLINK_ABI_DEPENDS.libphonenumber+=	libphonenumber>=9.0.44
.endif
BUILDLINK_PKGSRCDIR.libphonenumber?=	../../comms/libphonenumber

# The library is built with std::mutex. Public headers require the same
# macro on platforms other than Linux, macOS, and Windows.
BUILDLINK_CPPFLAGS.libphonenumber+=	-DI18N_PHONENUMBERS_USE_STDMUTEX

.include "../../devel/protobuf/buildlink3.mk"
.include "../../textproc/icu/buildlink3.mk"
.endif	# LIBPHONENUMBER_BUILDLINK3_MK

BUILDLINK_TREE+=	-libphonenumber
