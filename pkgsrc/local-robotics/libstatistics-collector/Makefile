# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	libstatistics_collector-2.1.2
PKGNAME=	libstatistics-collector-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-tooling/libstatistics_collector/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-tooling/libstatistics_collector
COMMENT=	ROS 2 message statistics collector
LICENSE=	apache-2.0

ROS_MODULES+=	.

.include "../../local-robotics/rcl/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
