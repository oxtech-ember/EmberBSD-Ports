# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rmw-cyclonedds-cpp

.if !defined(RMW_CYCLONEDDS_CPP_BUILDLINK3_MK)
RMW_CYCLONEDDS_CPP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rmw-cyclonedds-cpp+=	rmw-cyclonedds-cpp-[0-9]*
BUILDLINK_PKGSRCDIR.rmw-cyclonedds-cpp?=	../../local-robotics/rmw-cyclonedds-cpp
BUILDLINK_CONTENTS_FILTER.rmw-cyclonedds-cpp=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/cyclonedds/buildlink3.mk"
.include "../../local-robotics/rmw-dds-common/buildlink3.mk"
.include "../../local-robotics/tracetools/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rmw-cyclonedds-cpp
