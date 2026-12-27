# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	backward_ros-1.0.8
PKGNAME=	backward-ros-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/pal-robotics/backward_ros/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/pal-robotics/backward_ros
COMMENT=	Stack traces for ROS 2 applications
LICENSE=	mit

ROS_LICENSE=	LICENSE.txt
ROS_MODULES+=	.
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
