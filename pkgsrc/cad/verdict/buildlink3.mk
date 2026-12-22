BUILDLINK_TREE+= verdict

.if !defined(VERDICT_BUILDLINK3_MK)
VERDICT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.verdict+= verdict>=1.4.5
BUILDLINK_PKGSRCDIR.verdict?= ../../cad/verdict

.endif

BUILDLINK_TREE+= -verdict
