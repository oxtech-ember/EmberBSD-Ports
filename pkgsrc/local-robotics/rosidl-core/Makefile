# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rosidl_core-0.4.3
PKGNAME=	rosidl-core-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rosidl_core/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rosidl_core
COMMENT=	C and C++ ROS 2 interface generation and runtime discovery
LICENSE=	apache-2.0

ROS_MODULES+=	rosidl_core_runtime
ROS_MODULES+=	rosidl_core_generators

.include "../../local-robotics/rosidl-typesupport/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
