# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rcpputils-2.14.5
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rcpputils/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rcpputils
COMMENT=	C++ utilities for ROS 2 shared libraries, files and threads
LICENSE=	apache-2.0 AND modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/rcutils/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
