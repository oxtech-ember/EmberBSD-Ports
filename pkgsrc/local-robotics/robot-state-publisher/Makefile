# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	robot_state_publisher-3.5.6
PKGNAME=	robot-state-publisher-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/robot_state_publisher/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/robot_state_publisher
COMMENT=	Publish link transforms from a robot description and joint states
LICENSE=	modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../local-robotics/kdl-parser/buildlink3.mk"
.include "../../devel/orocos-kdl/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
