# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	pal_statistics-2.8.2
PKGNAME=	pal-statistics-${DISTNAME:C/^.*-//}
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/pal-robotics/pal_statistics/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/pal-robotics/pal_statistics
COMMENT=	Publish measurements from ROS 2 controllers
LICENSE=	mit

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	pal_statistics_msgs
ROS_MODULES+=	pal_statistics

post-patch:
	${CP} ${FILESDIR}/pal_statistics-target.cmake ${WRKSRC}/pal_statistics/

.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
ROS_LICENSE=	pal_statistics/LICENSE
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
