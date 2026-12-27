# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	pcl-ros

.if !defined(PCL_ROS_BUILDLINK3_MK)
PCL_ROS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.pcl-ros+=	pcl-ros-[0-9]*
BUILDLINK_PKGSRCDIR.pcl-ros?=	../../local-robotics/pcl-ros
BUILDLINK_CONTENTS_FILTER.pcl-ros=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/pcl-conversions/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rosbag2-cpp/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../graphics/pcl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-pcl-ros
