# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	pluginlib-5.8.6
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/pluginlib/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/pluginlib
COMMENT=	Load plugins from the ROS 2 resource index
LICENSE=	modified-bsd

ROS_MODULES+=	pluginlib

.include "../../local-robotics/class-loader/buildlink3.mk"
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
