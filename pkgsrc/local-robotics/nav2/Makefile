# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	navigation2-1.5.4
PKGNAME=	nav2-${DISTNAME:C/^.*-//}
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-planning/navigation2/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-planning/navigation2
COMMENT=	ROS 2 navigation, localization, behaviors and collision monitoring
LICENSE=	apache-2.0 AND modified-bsd AND mit AND gnu-lgpl-v2.1

USE_TOOLS+=	pkg-config
CMAKE_CONFIGURE_ARGS+=	-DNAV2_GROOT_MONITOR=OFF

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	nav2_common
ROS_MODULES+=	nav2_msgs
ROS_MODULES+=	nav2_ros_common
ROS_MODULES+=	nav2_util
ROS_MODULES+=	nav2_voxel_grid
ROS_MODULES+=	nav2_behavior_tree
ROS_MODULES+=	nav2_costmap_2d
ROS_MODULES+=	nav2_core
ROS_MODULES+=	nav2_navfn_planner
ROS_MODULES+=	nav2_planner
ROS_MODULES+=	nav2_controller
ROS_MODULES+=	nav2_regulated_pure_pursuit_controller
ROS_MODULES+=	nav2_lifecycle_manager
ROS_MODULES+=	nav2_bt_navigator
ROS_MODULES+=	nav2_map_server
ROS_MODULES+=	nav2_amcl
ROS_MODULES+=	nav2_behaviors
ROS_MODULES+=	nav2_velocity_smoother
ROS_MODULES+=	nav2_collision_monitor

.include "../../local-robotics/angles/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/diagnostic-updater/buildlink3.mk"
.include "../../local-robotics/backward-ros/buildlink3.mk"
.include "../../local-robotics/geographic-msgs/buildlink3.mk"
.include "../../local-robotics/bond-core/buildlink3.mk"
.include "../../local-robotics/navigation-msgs/buildlink3.mk"
.include "../../local-robotics/laser-geometry/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/point-cloud-transport/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../devel/behaviortree-cpp/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../graphics/GraphicsMagick/buildlink3.mk"
.include "../../devel/libuuid/buildlink3.mk"
.include "../../textproc/yaml-cpp/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
