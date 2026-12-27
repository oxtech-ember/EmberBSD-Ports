# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	geometric_shapes-2.3.4
PKGNAME=	geometric-shapes-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-planning/geometric_shapes/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-planning/geometric_shapes
COMMENT=	Geometry models and operations for ROS 2
LICENSE=	modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/eigen3-cmake-module/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../net/console_bridge/buildlink3.mk"
.include "../../local-robotics/eigen-stl-containers/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/random-numbers/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/resource-retriever/buildlink3.mk"
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../multimedia/assimp/buildlink3.mk"
.include "../../math/qhull/buildlink3.mk"
.include "../../local-robotics/fcl/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
