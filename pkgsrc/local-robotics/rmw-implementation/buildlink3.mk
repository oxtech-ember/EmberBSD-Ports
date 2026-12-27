# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rmw-implementation

.if !defined(RMW_IMPLEMENTATION_BUILDLINK3_MK)
RMW_IMPLEMENTATION_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rmw-implementation+=	rmw-implementation-[0-9]*
BUILDLINK_PKGSRCDIR.rmw-implementation?=	../../local-robotics/rmw-implementation
BUILDLINK_CONTENTS_FILTER.rmw-implementation=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../local-robotics/rmw-cyclonedds-cpp/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rmw-implementation
