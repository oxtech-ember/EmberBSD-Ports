# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ros2_control-6.14.0
PKGNAME=	ros2-control-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-controls/ros2_control/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-controls/ros2_control
COMMENT=	ROS 2 controller manager and hardware interfaces
LICENSE=	apache-2.0 AND modified-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	controller_manager_msgs
ROS_MODULES+=	joint_limits
ROS_MODULES+=	hardware_interface
ROS_MODULES+=	controller_interface
ROS_MODULES+=	controller_manager

.include "../../local-robotics/realtime-tools/buildlink3.mk"
.include "../../local-robotics/control-msgs/buildlink3.mk"
.include "../../local-robotics/pal-statistics/buildlink3.mk"
.include "../../local-robotics/backward-ros/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/urdf/buildlink3.mk"
.include "../../local-robotics/diagnostic-updater/buildlink3.mk"
.include "../../local-robotics/generate-parameter-library/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"

# The upstream install rules copy entire header directories.
post-patch:
	${RM} -f ${WRKSRC}/controller_manager/include/controller_manager/controller_manager.hpp.orig
	${RM} -f ${WRKSRC}/hardware_interface/include/hardware_interface/types/statistics_types.hpp.orig

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
