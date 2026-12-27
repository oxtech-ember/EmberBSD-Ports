# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
.include "Makefile.common"
PKGNAME=	cv-bridge-${DISTNAME:C/^.*-//}
CATEGORIES=	devel

COMMENT=	Convert ROS 2 image messages to OpenCV images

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
