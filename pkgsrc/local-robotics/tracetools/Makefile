# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ros2_tracing-8.10.3
PKGNAME=	tracetools-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/ros2_tracing/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/ros2_tracing
COMMENT=	ROS 2 tracing interface
LICENSE=	apache-2.0

ROS_MODULES+=	tracetools

.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
