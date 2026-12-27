# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	image_common-6.4.11
PKGNAME=	image-transport-${DISTNAME:C/^.*-//}
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-perception/image_common/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-perception/image_common
COMMENT=	Transport plugins for ROS 2 images
LICENSE=	modified-bsd

ROS_MODULES+=	image_transport

post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
