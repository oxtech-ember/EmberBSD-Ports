# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	navigation_msgs-2.6.1
PKGNAME=	navigation-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-planning/navigation_msgs/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-planning/navigation_msgs
COMMENT=	Map messages for ROS 2 navigation
LICENSE=	2-clause-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	map_msgs

# Install the distribution notice with the standard ROS license target.
post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
