# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rcl_interfaces-2.4.5
PKGNAME=	rcl-interfaces-${DISTNAME:C/^.*-//}
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rcl_interfaces/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rcl_interfaces
COMMENT=	ROS 2 builtin, parameter, action and lifecycle interfaces
LICENSE=	apache-2.0

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	builtin_interfaces
# rosidl looks up service_msgs when it processes the first .srv file.
ROS_MODULES+=	service_msgs
ROS_MODULES+=	rcl_interfaces
ROS_MODULES+=	statistics_msgs
ROS_MODULES+=	rosgraph_msgs
ROS_MODULES+=	type_description_interfaces
ROS_MODULES+=	lifecycle_msgs
ROS_MODULES+=	action_msgs
ROS_MODULES+=	composition_interfaces

.include "../../local-robotics/unique-identifier-msgs/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
