BUILDLINK_TREE+=	onnx

.if !defined(ONNX_BUILDLINK3_MK)
ONNX_BUILDLINK3_MK:=

BUILDLINK_FILES.onnx+=	share/licenses/onnx/*
BUILDLINK_API_DEPENDS.onnx+=	onnx>=1.24.0
BUILDLINK_ABI_DEPENDS.onnx+=	onnx>=1.24.0
BUILDLINK_PKGSRCDIR.onnx?=	../../local-ai/onnx

.include "../../devel/protobuf/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-onnx
