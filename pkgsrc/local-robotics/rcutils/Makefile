# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rcutils-7.1.5
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rcutils/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rcutils
COMMENT=	C utilities for ROS 2 error handling, containers, clocks and processes
LICENSE=	apache-2.0

ROS_MODULES+=	.

.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
