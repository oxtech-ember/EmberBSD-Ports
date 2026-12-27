# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	class_loader-2.9.5
PKGNAME=	class-loader-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/class_loader/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/class_loader
COMMENT=	Load shared libraries for ROS 2 components
LICENSE=	modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/rcpputils/buildlink3.mk"
.include "../../net/console_bridge/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
