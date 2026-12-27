# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rmw_dds_common-6.0.0
PKGNAME=	rmw-dds-common-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rmw_dds_common/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rmw_dds_common
COMMENT=	Shared ROS 2 DDS graph and middleware support
LICENSE=	apache-2.0

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	rmw_dds_common

.include "../../local-robotics/rmw/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
