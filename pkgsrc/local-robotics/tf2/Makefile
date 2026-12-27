# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	geometry2-0.45.13
PKGNAME=	tf2-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/geometry2/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/geometry2
COMMENT=	Coordinate transforms for ROS 2
LICENSE=	modified-bsd

ROS_MODULES+=	tf2

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
