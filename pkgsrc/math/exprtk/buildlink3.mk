BUILDLINK_TREE+= exprtk

.if !defined(EXPRTK_BUILDLINK3_MK)
EXPRTK_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.exprtk+= exprtk>=0.0.3
BUILDLINK_PKGSRCDIR.exprtk?= ../../math/exprtk

.endif

BUILDLINK_TREE+= -exprtk
