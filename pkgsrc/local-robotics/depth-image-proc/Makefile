# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
PKGNAME=	depth-image-proc-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
COMMENT=	ROS 2 depth image processing components
ROS_MODULES+=	depth_image_proc

.include "../image-proc/Makefile.common"
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/class-loader/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/cv-bridge/buildlink3.mk"
.include "../../local-robotics/image-geometry/buildlink3.mk"
.include "../../local-robotics/image-proc/buildlink3.mk"
.include "../../local-robotics/image-transport/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/stereo-msgs/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
