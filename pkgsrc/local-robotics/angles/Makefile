# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	angles-1.16.1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/angles/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/angles
COMMENT=	Angle normalization and shortest angular distance for ROS 2
LICENSE=	modified-bsd
ROS_LICENSE=	angles/include/angles/angles.h

ROS_MODULES+=	angles

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
