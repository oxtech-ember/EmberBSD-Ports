# $NetBSD$

BUILDLINK_TREE+=	wasi-libcxx
BUILDLINK_DEPMETHOD.wasi-libcxx?= build
.if !defined(WASI_LIBCXX_BUILDLINK3_MK)
WASI_LIBCXX_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.wasi-libcxx+=	wasi-libcxx>=23.1.8nb2
BUILDLINK_PKGSRCDIR.wasi-libcxx?=	../../lang/wasi-libcxx
.endif
BUILDLINK_TREE+=	-wasi-libcxx
