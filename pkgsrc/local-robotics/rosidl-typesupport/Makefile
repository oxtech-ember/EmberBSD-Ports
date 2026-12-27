# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rosidl_typesupport-3.4.2
PKGNAME=	rosidl-typesupport-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rosidl_typesupport/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rosidl_typesupport
COMMENT=	ROS 2 C and C++ type support dispatch libraries
LICENSE=	apache-2.0

ROS_MODULES+=	rosidl_typesupport_c
ROS_MODULES+=	rosidl_typesupport_cpp

.include "../../local-robotics/rosidl-runtime/buildlink3.mk"
.include "../../local-robotics/rcpputils/buildlink3.mk"

REPLACE_PYTHON+=	rosidl_typesupport_*/bin/rosidl_typesupport_*
.include "../ros2.mk"
.include "../../lang/python/application.mk"
.include "../../mk/bsd.pkg.mk"
