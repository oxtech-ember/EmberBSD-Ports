# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ament-cmake-ros-core

.if !defined(AMENT_CMAKE_ROS_CORE_BUILDLINK3_MK)
AMENT_CMAKE_ROS_CORE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ament-cmake-ros-core+=	ament-cmake-ros-core-[0-9]*
BUILDLINK_PKGSRCDIR.ament-cmake-ros-core?=	../../local-robotics/ament-cmake-ros-core
BUILDLINK_CONTENTS_FILTER.ament-cmake-ros-core=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-ament-cmake-ros-core
