# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ros2-control-cmake

.if !defined(ROS2_CONTROL_CMAKE_BUILDLINK3_MK)
ROS2_CONTROL_CMAKE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ros2-control-cmake+=	ros2-control-cmake-[0-9]*
BUILDLINK_PKGSRCDIR.ros2-control-cmake?=	../../local-robotics/ros2-control-cmake
BUILDLINK_CONTENTS_FILTER.ros2-control-cmake=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-ros2-control-cmake
