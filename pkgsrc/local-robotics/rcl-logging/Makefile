# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rcl_logging-3.4.1
PKGNAME=	rcl-logging-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rcl_logging/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rcl_logging
COMMENT=	ROS 2 logging interface and null external log sink
LICENSE=	apache-2.0

ROS_MODULES+=	rcl_logging_interface
ROS_MODULES+=	rcl_logging_noop

.include "../../local-robotics/rcutils/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
