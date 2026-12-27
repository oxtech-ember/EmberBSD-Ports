# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	tracetools

.if !defined(TRACETOOLS_BUILDLINK3_MK)
TRACETOOLS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.tracetools+=	tracetools-[0-9]*
BUILDLINK_PKGSRCDIR.tracetools?=	../../local-robotics/tracetools
BUILDLINK_CONTENTS_FILTER.tracetools=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-tracetools
