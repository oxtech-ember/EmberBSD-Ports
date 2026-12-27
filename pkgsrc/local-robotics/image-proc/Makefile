# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
PKGNAME=	image-proc-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
COMMENT=	ROS 2 image rectification and processing components
ROS_MODULES+=	tracetools_image_pipeline
ROS_MODULES+=	image_proc
USE_TOOLS+=	pkg-config
CMAKE_CONFIGURE_ARGS+=	-DTRACETOOLS_DISABLED=ON
CMAKE_CONFIGURE_ARGS+=	-DTRACETOOLS_STATUS_CHECKING_TOOL=OFF

post-install:
	${INSTALL_DATA} ${FILESDIR}/LICENSE-Apache ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/LICENSE-Apache

.include "Makefile.common"
LICENSE=	apache-2.0 AND modified-bsd
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/cv-bridge/buildlink3.mk"
.include "../../local-robotics/image-geometry/buildlink3.mk"
.include "../../local-robotics/image-transport/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../local-robotics/tracetools/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
