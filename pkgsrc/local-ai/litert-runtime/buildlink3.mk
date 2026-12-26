# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	litert-runtime

.if !defined(LITERT_RUNTIME_BUILDLINK3_MK)
LITERT_RUNTIME_BUILDLINK3_MK:=

.include "../../devel/litert/version.mk"
BUILDLINK_API_DEPENDS.litert-runtime+=	litert-runtime>=${LITERT_VERSION}nb1
BUILDLINK_FILES.litert-runtime+=	lib/litert/*.a
BUILDLINK_PKGSRCDIR.litert-runtime?=	../../local-ai/litert-runtime
.include "../../devel/abseil/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-litert-runtime
