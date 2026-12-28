# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ros2-controllers

.if !defined(ROS2_CONTROLLERS_BUILDLINK3_MK)
ROS2_CONTROLLERS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ros2-controllers+=	ros2-controllers-[0-9]*
BUILDLINK_PKGSRCDIR.ros2-controllers?=	../../local-robotics/ros2-controllers
BUILDLINK_CONTENTS_FILTER.ros2-controllers=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ros2-control/buildlink3.mk"
.include "../../local-robotics/control-toolbox/buildlink3.mk"
.include "../../local-robotics/angles/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-ros2-controllers
