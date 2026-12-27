# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	urdf-2.13.2
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/urdf/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/urdf
COMMENT=	Parse robot descriptions with a shared URDF provider
LICENSE=	modified-bsd

ROS_MODULES+=	urdf_parser_plugin
ROS_MODULES+=	urdf

.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/urdfdom/buildlink3.mk"
.include "../../local-robotics/urdfdom_headers/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
