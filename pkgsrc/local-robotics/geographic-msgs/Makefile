# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	geographic_info-1.0.7
PKGNAME=	geographic-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-geographic-info/geographic_info/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-geographic-info/geographic_info
COMMENT=	ROS 2 geographic coordinates and map interfaces
LICENSE=	modified-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	geographic_msgs

# Install the distribution notice with the standard ROS license target.
post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
