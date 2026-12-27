# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	diagnostics-4.4.7
PKGNAME=	diagnostic-updater-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/diagnostics/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/diagnostics
COMMENT=	Publish diagnostic data from C++ ROS 2 nodes
LICENSE=	modified-bsd

ROS_MODULES+=	diagnostic_updater

.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
