# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	realtime_tools-5.6.1
PKGNAME=	realtime-tools-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-controls/realtime_tools/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-controls/realtime_tools
COMMENT=	Scheduling and thread helpers for ROS 2 controllers
LICENSE=	modified-bsd

ROS_MODULES+=	realtime_tools

.include "../../local-robotics/ros2-control-cmake/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"

# The upstream install rules copy entire header directories.
post-patch:
	${RM} -f ${WRKSRC}/realtime_tools/include/realtime_tools/realtime_server_goal_handle.hpp.orig
	${RM} -f ${WRKSRC}/realtime_tools/include/realtime_tools/realtime_thread_safe_box.hpp.orig

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
