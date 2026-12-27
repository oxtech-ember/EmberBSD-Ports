# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	point_cloud_transport-5.4.4
PKGNAME=	point-cloud-transport-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-perception/point_cloud_transport/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-perception/point_cloud_transport
COMMENT=	Transport plugins for ROS 2 point clouds
LICENSE=	modified-bsd

ROS_MODULES+=	point_cloud_transport

.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcpputils/buildlink3.mk"
.include "../../local-robotics/rmw/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
