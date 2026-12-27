# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	common_interfaces-5.9.5
PKGNAME=	common-interfaces-${DISTNAME:C/^.*-//}
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/common_interfaces/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/common_interfaces
COMMENT=	Standard and geometry messages for ROS 2
LICENSE=	apache-2.0

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	std_msgs
ROS_MODULES+=	geometry_msgs
ROS_MODULES+=	sensor_msgs
ROS_MODULES+=	std_srvs
ROS_MODULES+=	nav_msgs
ROS_MODULES+=	diagnostic_msgs
ROS_MODULES+=	trajectory_msgs
ROS_MODULES+=	shape_msgs
ROS_MODULES+=	visualization_msgs

.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
ROS_LICENSE=	std_msgs/LICENSE
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
