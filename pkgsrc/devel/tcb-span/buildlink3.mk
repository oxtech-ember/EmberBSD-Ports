# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+= tcb-span
.if !defined(TCB_SPAN_BUILDLINK3_MK)
TCB_SPAN_BUILDLINK3_MK:=
BUILDLINK_DEPMETHOD.tcb-span?= build
BUILDLINK_API_DEPENDS.tcb-span+= tcb-span>=20220615nb2
BUILDLINK_PKGSRCDIR.tcb-span?= ../../devel/tcb-span
BUILDLINK_CONTENTS_FILTER.tcb-span=	${EGREP} '^(include|share/tcb_span)/'
.endif
BUILDLINK_TREE+= -tcb-span
