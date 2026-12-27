# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rtabmap-ros
.if !defined(RTABMAP_ROS_BUILDLINK3_MK)
RTABMAP_ROS_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.rtabmap-ros+=	rtabmap-ros-[0-9]*
BUILDLINK_PKGSRCDIR.rtabmap-ros?=	../../local-robotics/rtabmap-ros
BUILDLINK_CONTENTS_FILTER.rtabmap-ros=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rtabmap/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/cv-bridge/buildlink3.mk"
.include "../../local-robotics/image-transport/buildlink3.mk"
.include "../../local-robotics/image-geometry/buildlink3.mk"
.include "../../local-robotics/laser-geometry/buildlink3.mk"
.include "../../local-robotics/diagnostic-updater/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/pcl-conversions/buildlink3.mk"
.include "../../local-robotics/pcl-ros/buildlink3.mk"
.include "../../local-robotics/stereo-msgs/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-rtabmap-ros
