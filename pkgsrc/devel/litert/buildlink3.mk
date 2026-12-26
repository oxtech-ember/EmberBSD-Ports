# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	litert

.if !defined(LITERT_BUILDLINK3_MK)
LITERT_BUILDLINK3_MK:=

.include "../../devel/litert/version.mk"
BUILDLINK_API_DEPENDS.litert+=	litert-source>=${LITERT_VERSION}nb1
BUILDLINK_PKGSRCDIR.litert?=	../../devel/litert
BUILDLINK_DEPMETHOD.litert?=	build
# Select public and internal headers plus the operator sources used by the engine.
BUILDLINK_CONTENTS_FILTER.litert= ${GREP} -E '^share/litert-source/((litert|tflite|tensor)/.*[.](h|inc|fbs)|tensor/.*[.]cc|litert/experimental/custom_ops/gated_delta_net/.*[.]cc)$$'
.endif

BUILDLINK_TREE+=	-litert
