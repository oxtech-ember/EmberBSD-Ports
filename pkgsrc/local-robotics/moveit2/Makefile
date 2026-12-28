# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	moveit2-2.15.3
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/moveit/moveit2/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/moveit/moveit2
COMMENT=	ROS 2 motion planning for robot manipulators
LICENSE=	modified-bsd

ROS_LICENSE=	LICENSE.txt
ROS_MODULES+=	moveit_common
ROS_MODULES+=	moveit_core
ROS_MODULES+=	moveit_ros/occupancy_map_monitor
ROS_MODULES+=	moveit_ros/planning
ROS_MODULES+=	moveit_planners/ompl
ROS_MODULES+=	moveit_kinematics
ROS_MODULES+=	moveit_ros/move_group
ROS_MODULES+=	moveit_plugins/moveit_simple_controller_manager
ROS_MODULES+=	moveit_plugins/moveit_ros_control_interface
ROS_MODULES+=	moveit_ros/warehouse
ROS_MODULES+=	moveit_ros/planning_interface
ROS_MODULES+=	moveit_ros/moveit_servo

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/angles/buildlink3.mk"
.include "../../devel/bullet/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/eigen-stl-containers/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../local-robotics/eigen3-cmake-module/buildlink3.mk"
.include "../../local-robotics/fcl/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../local-robotics/generate-parameter-library/buildlink3.mk"
.include "../../local-robotics/geometric-shapes/buildlink3.mk"
.include "../../local-robotics/kdl-parser/buildlink3.mk"
.include "../../local-robotics/moveit-msgs/buildlink3.mk"
.include "../../local-robotics/control-msgs/buildlink3.mk"
.include "../../local-robotics/realtime-tools/buildlink3.mk"
.include "../../local-robotics/ros2-control/buildlink3.mk"
.include "../../local-robotics/warehouse-ros/buildlink3.mk"
.include "../../local-robotics/octomap/buildlink3.mk"
.include "../../local-robotics/octomap-msgs/buildlink3.mk"
.include "../../devel/orocos-kdl/buildlink3.mk"
.include "../../local-robotics/osqp/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/random-numbers/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rmw-implementation/buildlink3.mk"
.include "../../local-robotics/rsl/buildlink3.mk"
.include "../../local-robotics/ruckig/buildlink3.mk"
.include "../../local-robotics/srdfdom/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../local-robotics/urdf/buildlink3.mk"
.include "../../local-robotics/urdfdom/buildlink3.mk"
.include "../../local-robotics/urdfdom_headers/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
# Boost.Iostreams exports a bare zstd link item.
.include "../../archivers/zstd/buildlink3.mk"
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/ompl/buildlink3.mk"
.include "../../local-robotics/class-loader/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
