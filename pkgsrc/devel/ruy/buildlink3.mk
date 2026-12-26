# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ruy

.if !defined(RUY_BUILDLINK3_MK)
RUY_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ruy+=	ruy-source>=0.0.20261214
BUILDLINK_PKGSRCDIR.ruy?=	../../devel/ruy
BUILDLINK_DEPMETHOD.ruy?=	build
BUILDLINK_CONTENTS_FILTER.ruy=	${GREP} '^share/ruy-source/'
.endif

BUILDLINK_TREE+=	-ruy
