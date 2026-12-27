# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rmw_cyclonedds-4.1.7
PKGNAME=	rmw-cyclonedds-cpp-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rmw_cyclonedds/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rmw_cyclonedds
COMMENT=	ROS 2 middleware implementation for Eclipse Cyclone DDS
LICENSE=	apache-2.0

ROS_MODULES+=	rmw_cyclonedds_cpp

.include "../../local-robotics/cyclonedds/buildlink3.mk"
.include "../../local-robotics/rmw-dds-common/buildlink3.mk"
.include "../../local-robotics/tracetools/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
