# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	apriltag_ros-3.4.0
PKGNAME=	apriltag-ros-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/christianrauch/apriltag_ros/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/christianrauch/apriltag_ros
COMMENT=	ROS 2 AprilTag detection node and component
LICENSE=	mit

ROS_MODULES+=	.

.include "../../local-robotics/apriltag/buildlink3.mk"
.include "../../local-robotics/apriltag-msgs/buildlink3.mk"
.include "../../local-robotics/cv-bridge/buildlink3.mk"
.include "../../local-robotics/image-transport/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
