# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	message_filters-7.4.5
PKGNAME=	message-filters-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/message_filters/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/message_filters
COMMENT=	Synchronize and filter ROS 2 messages
LICENSE=	modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
