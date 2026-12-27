# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	apriltag-ros

.if !defined(APRILTAG_ROS_BUILDLINK3_MK)
APRILTAG_ROS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.apriltag-ros+=	apriltag-ros>=3.4.0
BUILDLINK_PKGSRCDIR.apriltag-ros?=	../../local-robotics/apriltag-ros
BUILDLINK_CONTENTS_FILTER.apriltag-ros=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/apriltag/buildlink3.mk"
.include "../../local-robotics/apriltag-msgs/buildlink3.mk"
.include "../../local-robotics/cv-bridge/buildlink3.mk"
.include "../../local-robotics/image-transport/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"

.endif

BUILDLINK_TREE+=	-apriltag-ros
