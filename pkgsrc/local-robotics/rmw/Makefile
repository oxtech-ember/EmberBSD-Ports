# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rmw-7.10.3
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rmw/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rmw
COMMENT=	ROS 2 middleware interface and provider selection modules
LICENSE=	apache-2.0

ROS_MODULES+=	rmw
ROS_MODULES+=	rmw_implementation_cmake
ROS_MODULES+=	rmw_security_common

.include "../../local-robotics/rosidl-dynamic-typesupport/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
