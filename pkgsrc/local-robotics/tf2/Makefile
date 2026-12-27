# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	geometry2-0.45.13
PKGNAME=	tf2-${DISTNAME:C/^.*-//}
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/geometry2/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/geometry2
COMMENT=	Coordinate transforms for ROS 2
LICENSE=	modified-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	tf2
ROS_MODULES+=	tf2_msgs
ROS_MODULES+=	tf2_ros
ROS_MODULES+=	tf2_geometry_msgs
ROS_MODULES+=	tf2_eigen
ROS_MODULES+=	tf2_kdl
ROS_MODULES+=	tf2_sensor_msgs

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/orocos-kdl/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
