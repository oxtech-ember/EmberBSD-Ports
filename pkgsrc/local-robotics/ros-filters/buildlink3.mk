# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ros-filters

.if !defined(ROS_FILTERS_BUILDLINK3_MK)
ROS_FILTERS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ros-filters+=	ros-filters-[0-9]*
BUILDLINK_PKGSRCDIR.ros-filters?=	../../local-robotics/ros-filters
BUILDLINK_CONTENTS_FILTER.ros-filters=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-ros-filters
