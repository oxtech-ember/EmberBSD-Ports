# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rosidl_dynamic_typesupport-0.4.1
PKGNAME=	rosidl-dynamic-typesupport-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rosidl_dynamic_typesupport/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rosidl_dynamic_typesupport
COMMENT=	Dynamic message type support for ROS 2
LICENSE=	apache-2.0

ROS_MODULES+=	.

.include "../../local-robotics/rosidl-runtime/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
