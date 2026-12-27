# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	geographic_info-1.0.7
PKGNAME=	geographic-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-geographic-info/geographic_info/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-geographic-info/geographic_info
COMMENT=	ROS 2 geographic coordinates and map interfaces
# Upstream declares BSD in package.xml without the license text.
# Keep this package local until the upstream terms are confirmed.
NO_BIN_ON_FTP=	Upstream declares BSD without the license text
NO_BIN_ON_CDROM=	${NO_BIN_ON_FTP}
LICENSE=	modified-bsd
ROS_LICENSE=	geographic_msgs/package.xml

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	geographic_msgs

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
