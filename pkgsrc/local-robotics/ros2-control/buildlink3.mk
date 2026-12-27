# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ros2-control

.if !defined(ROS2_CONTROL_BUILDLINK3_MK)
ROS2_CONTROL_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ros2-control+=	ros2-control-[0-9]*
BUILDLINK_ABI_DEPENDS.ros2-control+=	ros2-control>=6.15.0
BUILDLINK_PKGSRCDIR.ros2-control?=	../../local-robotics/ros2-control
BUILDLINK_CONTENTS_FILTER.ros2-control=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/realtime-tools/buildlink3.mk"
.include "../../local-robotics/control-msgs/buildlink3.mk"
.include "../../local-robotics/pal-statistics/buildlink3.mk"
.include "../../local-robotics/backward-ros/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/urdf/buildlink3.mk"
.include "../../local-robotics/diagnostic-updater/buildlink3.mk"
.include "../../local-robotics/generate-parameter-library/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-ros2-control
