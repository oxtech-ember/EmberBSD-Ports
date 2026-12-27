# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	srdfdom-2.0.9
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-planning/srdfdom/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-planning/srdfdom
COMMENT=	Semantic Robot Description Format parser
LICENSE=	modified-bsd

ROS_LICENSE=	LICENSE.txt
ROS_MODULES+=	.

.include "../../devel/boost-headers/buildlink3.mk"
.include "../../net/console_bridge/buildlink3.mk"
.include "../../local-robotics/urdf/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
