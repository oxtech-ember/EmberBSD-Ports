# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	pcl_msgs-1.0.0
PKGNAME=	pcl-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-perception/pcl_msgs/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-perception/pcl_msgs
COMMENT=	Point cloud messages and services for ROS 2
LICENSE=	modified-bsd

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	.
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_CXX_STANDARD=17

# The release omits the license. Use the notice from the ROS 2 branch.
# https://github.com/ros-perception/pcl_msgs/blob/8a925a7c4626df52dba7ccc5bda5900d63678880/LICENSE
post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
