# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rmw_implementation-3.1.8
PKGNAME=	rmw-implementation-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rmw_implementation/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rmw_implementation
COMMENT=	ROS 2 middleware selection and dispatch
LICENSE=	apache-2.0

ROS_MODULES+=	rmw_implementation

.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../local-robotics/rmw-cyclonedds-cpp/buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=	-DRMW_IMPLEMENTATION=rmw_cyclonedds_cpp
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
