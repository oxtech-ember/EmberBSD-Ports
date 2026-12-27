# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	control_msgs-6.11.0
PKGNAME=	control-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-controls/control_msgs/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-controls/control_msgs
COMMENT=	Messages and actions for ROS 2 controllers
LICENSE=	modified-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	control_msgs

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
