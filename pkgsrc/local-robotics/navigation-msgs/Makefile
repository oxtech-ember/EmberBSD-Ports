# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	navigation_msgs-2.6.1
PKGNAME=	navigation-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-planning/navigation_msgs/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-planning/navigation_msgs
COMMENT=	Map messages for ROS 2 navigation
# Upstream declares BSD in package.xml without the license text.
# Keep this package local until the upstream terms are confirmed.
NO_BIN_ON_FTP=	Upstream declares BSD without the license text
NO_BIN_ON_CDROM=	${NO_BIN_ON_FTP}
LICENSE=	modified-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	map_msgs
ROS_LICENSE=	map_msgs/package.xml

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
