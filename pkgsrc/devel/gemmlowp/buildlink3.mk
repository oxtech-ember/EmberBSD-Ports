# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	gemmlowp

.if !defined(GEMMLOWP_BUILDLINK3_MK)
GEMMLOWP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.gemmlowp+=	gemmlowp-source>=0.0.20231103
BUILDLINK_PKGSRCDIR.gemmlowp?=	../../devel/gemmlowp
BUILDLINK_DEPMETHOD.gemmlowp?=	build
BUILDLINK_CONTENTS_FILTER.gemmlowp=	${GREP} '^share/gemmlowp-source/'
.endif

BUILDLINK_TREE+=	-gemmlowp
