# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ros2_controllers-6.11.1
PKGNAME=	ros2-controllers-${DISTNAME:C/^.*-//}
PKGREVISION=	3
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-controls/ros2_controllers/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-controls/ros2_controllers
COMMENT=	Joint, gripper and differential drive controllers for ROS 2
LICENSE=	apache-2.0

ROS_MODULES+=	joint_state_broadcaster
ROS_MODULES+=	diff_drive_controller
ROS_MODULES+=	joint_trajectory_controller
ROS_MODULES+=	parallel_gripper_controller

# The generator copies the buildlink symlink. Use the installed provider.
post-install:
	${LN} -sf ../control_toolbox/custom_validators.hpp \
	    ${DESTDIR}${PREFIX}/include/diff_drive_controller/custom_validators.hpp

.include "../../local-robotics/ros2-control/buildlink3.mk"
.include "../../local-robotics/control-toolbox/buildlink3.mk"
.include "../../local-robotics/angles/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
