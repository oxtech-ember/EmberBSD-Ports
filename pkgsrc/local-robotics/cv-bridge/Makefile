# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	vision_opencv-4.1.0
PKGNAME=	cv-bridge-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-perception/vision_opencv/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-perception/vision_opencv
COMMENT=	Convert ROS 2 image messages to OpenCV images
LICENSE=	apache-2.0 AND modified-bsd

ROS_MODULES+=	cv_bridge
CMAKE_CONFIGURE_ARGS+=	-DCV_BRIDGE_DISABLE_PYTHON=ON

post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcpputils/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
