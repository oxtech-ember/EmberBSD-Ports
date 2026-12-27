# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
PKGNAME=	image-geometry-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
COMMENT=	C++ camera geometry for ROS 2 images
ROS_MODULES+=	image_geometry
ROS_LICENSE=	LICENSE-BSD

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE-Apache ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/LICENSE-Apache

.include "../cv-bridge/Makefile.common"
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
