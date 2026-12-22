# $NetBSD$

BUILDLINK_TREE+=	crcpp

.if !defined(CRCPP_BUILDLINK3_MK)
CRCPP_BUILDLINK3_MK=

BUILDLINK_API_DEPENDS.crcpp+=	crcpp>=1.2.3.0
BUILDLINK_PKGSRCDIR.crcpp?=	../../devel/crcpp
BUILDLINK_FILES.crcpp+=	include/CRC.h
BUILDLINK_FILES.crcpp+=	share/cmake/crcpp/*.cmake

.endif

BUILDLINK_TREE+=	-crcpp
