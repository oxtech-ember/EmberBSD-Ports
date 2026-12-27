# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ament_cmake_ros-0.15.8
PKGNAME=	ament-cmake-ros-core-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/ament_cmake_ros/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/ament_cmake_ros
COMMENT=	ROS 2 defaults and export targets for ament
LICENSE=	apache-2.0

ROS_MODULES+=	ament_cmake_ros_core
ROS_MODULES+=	ament_cmake_ros

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
