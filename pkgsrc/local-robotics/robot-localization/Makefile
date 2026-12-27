# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	robot_localization-3.11.0
PKGNAME=	robot-localization-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/cra-ros-pkg/robot_localization/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/cra-ros-pkg/robot_localization
COMMENT=	ROS 2 sensor fusion and state estimation
LICENSE=	apache-2.0 AND modified-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	.

.include "../../local-robotics/angles/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/diagnostic-updater/buildlink3.mk"
.include "../../local-robotics/geographic-msgs/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../geography/geographiclib/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../textproc/yaml-cpp/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
