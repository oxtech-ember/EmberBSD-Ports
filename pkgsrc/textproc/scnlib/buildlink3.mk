BUILDLINK_TREE+= scnlib

.if !defined(SCNLIB_BUILDLINK3_MK)
SCNLIB_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.scnlib+= scnlib>=4.0.1
BUILDLINK_PKGSRCDIR.scnlib?= ../../textproc/scnlib

.include "../../math/fast_float/buildlink3.mk"
.endif

BUILDLINK_TREE+= -scnlib
