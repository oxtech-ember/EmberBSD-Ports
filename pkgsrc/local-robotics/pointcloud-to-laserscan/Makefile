# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	pointcloud_to_laserscan-2.1.1
PKGNAME=	pointcloud-to-laserscan-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-perception/pointcloud_to_laserscan/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-perception/pointcloud_to_laserscan
COMMENT=	Convert ROS 2 point clouds to laser scans and back
LICENSE=	modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/laser-geometry/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
