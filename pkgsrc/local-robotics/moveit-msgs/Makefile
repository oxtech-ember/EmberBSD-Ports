# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	moveit_msgs-2.7.2
PKGNAME=	moveit-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-planning/moveit_msgs/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-planning/moveit_msgs
COMMENT=	ROS 2 interfaces for MoveIt motion planning
# Keep the packages local until the BSD terms for the interfaces are resolved.
NO_BIN_ON_FTP=	Unconfirmed BSD variant for object_recognition_msgs
NO_BIN_ON_CDROM=	${NO_BIN_ON_FTP}
LICENSE=	modified-bsd

ROS_GENERATES_IDL=	yes
ROS_LICENSE=	LICENSE
ROS_MODULES+=	.

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../../local-robotics/octomap-msgs/buildlink3.mk"
.include "../../local-robotics/object-recognition-msgs/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
