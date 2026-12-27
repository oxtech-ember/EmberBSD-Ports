# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
.include "../pcl-ros/Makefile.common"
PKGNAME=	pcl-conversions-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
COMMENT=	Conversions between PCL data types and ROS 2 messages

ROS_MODULES+=	pcl_conversions

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pcl-msgs/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../graphics/pcl/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
