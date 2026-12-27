# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
.include "../rosbag2-storage/Makefile.common"
PKGNAME=	rosbag2-cpp-${DISTNAME:C/^.*-//}
CATEGORIES=	devel

COMMENT=	C++ API for ROS 2 bag recording and playback

ROS_MODULES+=	rosbag2_cpp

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
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
