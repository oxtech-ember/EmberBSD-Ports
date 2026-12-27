# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	laser_geometry-2.11.3
PKGNAME=	laser-geometry-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-perception/laser_geometry/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-perception/laser_geometry
COMMENT=	Project laser scans into point clouds
LICENSE=	modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
