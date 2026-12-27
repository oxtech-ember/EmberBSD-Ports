# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ros2_control_cmake-0.3.0
PKGNAME=	ros2-control-cmake-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-controls/ros2_control_cmake/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-controls/ros2_control_cmake
COMMENT=	CMake functions for ROS 2 controllers
LICENSE=	apache-2.0

ROS_MODULES+=	ros2_control_cmake

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
