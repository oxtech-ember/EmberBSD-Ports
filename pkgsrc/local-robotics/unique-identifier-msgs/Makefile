# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	unique_identifier_msgs-2.8.1
PKGNAME=	unique-identifier-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/unique_identifier_msgs/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/unique_identifier_msgs
COMMENT=	ROS 2 unique identifier message
LICENSE=	modified-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	.

.include "../../local-robotics/rosidl-core/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
