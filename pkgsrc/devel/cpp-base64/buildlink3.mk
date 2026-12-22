BUILDLINK_TREE+=	cpp-base64

.if !defined(CPP_BASE64_BUILDLINK3_MK)
CPP_BASE64_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.cpp-base64+=	cpp-base64>=20240522
BUILDLINK_PKGSRCDIR.cpp-base64?=	../../devel/cpp-base64
BUILDLINK_INCDIRS.cpp-base64?=	include/cpp-base64
BUILDLINK_FILES.cpp-base64+=	lib/libcppbase64.so*
.endif

BUILDLINK_TREE+=	-cpp-base64
