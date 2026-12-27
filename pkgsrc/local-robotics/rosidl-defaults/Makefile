# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rosidl_defaults-1.8.1
PKGNAME=	rosidl-defaults-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rosidl_defaults/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rosidl_defaults
COMMENT=	Default ROS 2 generator and runtime interfaces
LICENSE=	apache-2.0

ROS_MODULES+=	rosidl_default_runtime
ROS_MODULES+=	rosidl_default_generators

.include "../../local-robotics/rosidl-core/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
