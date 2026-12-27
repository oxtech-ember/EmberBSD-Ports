# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
.include "../rosbag2-storage/Makefile.common"
PKGNAME=	rosbag2-storage-${DISTNAME:C/^.*-//}
CATEGORIES=	devel

COMMENT=	Storage interface for ROS 2 bag recording and playback

ROS_MODULES+=	rosbag2_storage

.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcutils/buildlink3.mk"
.include "../../local-robotics/rmw/buildlink3.mk"
.include "../../textproc/yaml-cpp/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
