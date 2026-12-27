# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted), based on the official ROS 2 Lyrical release.
DISTNAME=	rtabmap_ros-0.23.13
PKGNAME=	rtabmap-ros-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/introlab/rtabmap_ros/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/introlab/rtabmap_ros
COMMENT=	Native C++ RTAB-Map ROS 2 mapping and localization
LICENSE=	modified-bsd

ROS_GENERATES_IDL=	yes
CONFIGURE_ENV+=	ROS_DISTRO=lyrical
ROS_MODULES+=	rtabmap_msgs
ROS_MODULES+=	rtabmap_conversions
ROS_MODULES+=	rtabmap_sync
ROS_MODULES+=	rtabmap_util
ROS_MODULES+=	rtabmap_odom
ROS_MODULES+=	rtabmap_slam

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_apriltag_msgs=TRUE
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_aruco_msgs=TRUE
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_aruco_markers_msgs=TRUE
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_aruco_opencv_msgs=TRUE
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_grid_map_ros=TRUE
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_nav2_msgs=TRUE
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_octomap_msgs=TRUE
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_ros2_aruco_interfaces=TRUE

# Scan-only mapping needs the optional distance field and ORB limit fixes.
BUILDLINK_API_DEPENDS.pcl-ros+=	pcl-ros>=2.11.0nb1
BUILDLINK_API_DEPENDS.rtabmap+=	rtabmap>=0.24.2nb3

.include "../../local-robotics/ament-cmake/buildlink3.mk"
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
.include "../../local-robotics/rtabmap/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
