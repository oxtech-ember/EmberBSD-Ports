# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	behaviortree-ros2

.if !defined(BEHAVIORTREE_ROS2_BUILDLINK3_MK)
BEHAVIORTREE_ROS2_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.behaviortree-ros2+=	behaviortree-ros2-[0-9]*
BUILDLINK_PKGSRCDIR.behaviortree-ros2?=	../../local-robotics/behaviortree-ros2
BUILDLINK_CONTENTS_FILTER.behaviortree-ros2=	${EGREP} '^(include|lib|share)/'
.include "../../devel/behaviortree-cpp/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/generate-parameter-library/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-behaviortree-ros2
