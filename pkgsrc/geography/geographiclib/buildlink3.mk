BUILDLINK_TREE+=	geographiclib

.if !defined(GEOGRAPHICLIB_BUILDLINK3_MK)
GEOGRAPHICLIB_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.geographiclib+=	geographiclib>=2.8
BUILDLINK_PKGSRCDIR.geographiclib?=	../../geography/geographiclib

.endif # GEOGRAPHICLIB_BUILDLINK3_MK

BUILDLINK_TREE+=	-geographiclib
