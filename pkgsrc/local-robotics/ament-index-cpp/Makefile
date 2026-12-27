# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ament_index-1.13.3
PKGNAME=	ament-index-cpp-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ament/ament_index/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ament/ament_index
COMMENT=	C++ access to the ROS 2 ament resource index
LICENSE=	apache-2.0

ROS_MODULES+=	ament_index_cpp

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
