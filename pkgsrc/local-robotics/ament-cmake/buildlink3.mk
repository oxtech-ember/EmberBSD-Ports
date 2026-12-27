# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ament-cmake

.if !defined(AMENT_CMAKE_BUILDLINK3_MK)
AMENT_CMAKE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ament-cmake+=	ament-cmake-[0-9]*
BUILDLINK_PKGSRCDIR.ament-cmake?=	../../local-robotics/ament-cmake
BUILDLINK_CONTENTS_FILTER.ament-cmake=	${EGREP} '^(include|lib|share)/'
.endif

BUILDLINK_TREE+=	-ament-cmake
