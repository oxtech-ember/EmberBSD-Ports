# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ament-index-cpp

.if !defined(AMENT_INDEX_CPP_BUILDLINK3_MK)
AMENT_INDEX_CPP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ament-index-cpp+=	ament-index-cpp-[0-9]*
BUILDLINK_PKGSRCDIR.ament-index-cpp?=	../../local-robotics/ament-index-cpp
BUILDLINK_CONTENTS_FILTER.ament-index-cpp=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-ament-index-cpp
