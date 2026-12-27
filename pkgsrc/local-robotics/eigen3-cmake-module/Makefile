# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	eigen3_cmake_module-0.6.0
PKGNAME=	eigen3-cmake-module-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/eigen3_cmake_module/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/eigen3_cmake_module
COMMENT=	CMake helper module for Eigen3 in ROS packages
LICENSE=	apache-2.0

ROS_MODULES+=	.

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
