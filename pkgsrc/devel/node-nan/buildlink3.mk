# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+= node-nan
.if !defined(NODE_NAN_BUILDLINK3_MK)
NODE_NAN_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.node-nan+= node-nan>=2.30.0
BUILDLINK_PKGSRCDIR.node-nan?= ../../devel/node-nan
BUILDLINK_DEPMETHOD.node-nan?= build
BUILDLINK_FILES.node-nan+= lib/node_modules/nan/*.h
BUILDLINK_INCDIRS.node-nan+= lib/node_modules/nan
.endif
BUILDLINK_TREE+= -node-nan
