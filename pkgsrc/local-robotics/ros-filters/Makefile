# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	filters-2.2.2
PKGNAME=	ros-filters-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/filters/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/filters
COMMENT=	Filter chains and signal processing plugins for ROS 2
LICENSE=	modified-bsd

ROS_MODULES+=	.

# Upstream keeps the notices in include/filters and src.
post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
