# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
.include "../pcl-conversions/Makefile.common"
PKGNAME=	pcl-ros-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
COMMENT=	ROS 2 nodes and components for PCL point cloud processing

ROS_MODULES+=	pcl_ros
DEPENDS+=	rosbag2-storage-mcap-[0-9]*:../../local-robotics/rosbag2-storage-mcap

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/pcl-conversions/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rosbag2-cpp/buildlink3.mk"
.include "../../local-robotics/rosbag2-storage/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../graphics/pcl/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
