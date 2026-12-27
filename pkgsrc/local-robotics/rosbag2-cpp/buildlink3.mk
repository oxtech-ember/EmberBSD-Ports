# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rosbag2-cpp

.if !defined(ROSBAG2_CPP_BUILDLINK3_MK)
ROSBAG2_CPP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rosbag2-cpp+=	rosbag2-cpp-[0-9]*
BUILDLINK_PKGSRCDIR.rosbag2-cpp?=	../../local-robotics/rosbag2-cpp
BUILDLINK_CONTENTS_FILTER.rosbag2-cpp=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcpputils/buildlink3.mk"
.include "../../local-robotics/rcutils/buildlink3.mk"
.include "../../local-robotics/rmw/buildlink3.mk"
.include "../../local-robotics/rmw-implementation/buildlink3.mk"
.include "../../local-robotics/rosbag2-storage/buildlink3.mk"
.include "../../local-robotics/rosidl-runtime/buildlink3.mk"
.include "../../local-robotics/rosidl-typesupport/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rosbag2-cpp
