# $NetBSD$

BUILDLINK_TREE+=	libprisma

.if !defined(LIBPRISMA_BUILDLINK3_MK)
LIBPRISMA_BUILDLINK3_MK:=
BUILDLINK_DEPMETHOD.libprisma?=	build
BUILDLINK_API_DEPENDS.libprisma+=	libprisma>=0.0.20261031
BUILDLINK_PKGSRCDIR.libprisma?=	../../devel/libprisma
.include "../../devel/boost-headers/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-libprisma
