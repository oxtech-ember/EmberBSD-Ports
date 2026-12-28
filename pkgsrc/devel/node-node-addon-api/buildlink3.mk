# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+= node-node-addon-api
.if !defined(NODE_NODE_ADDON_API_BUILDLINK3_MK)
NODE_NODE_ADDON_API_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.node-node-addon-api+= node-node-addon-api>=8.9.2
BUILDLINK_PKGSRCDIR.node-node-addon-api?= ../../devel/node-node-addon-api
BUILDLINK_DEPMETHOD.node-node-addon-api?= build
BUILDLINK_FILES.node-node-addon-api+= lib/node_modules/node-addon-api/*.h
BUILDLINK_INCDIRS.node-node-addon-api+= lib/node_modules/node-addon-api
.endif
BUILDLINK_TREE+= -node-node-addon-api
