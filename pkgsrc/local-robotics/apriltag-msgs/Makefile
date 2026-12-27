# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	apriltag_msgs-2.0.2
PKGNAME=	apriltag-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/christianrauch/apriltag_msgs/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/christianrauch/apriltag_msgs
COMMENT=	ROS 2 message definitions for AprilTag detections
LICENSE=	mit
ROS_GENERATES_IDL=	yes

post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

CMAKE_REQD+=	3.22
ROS_MODULES+=	.

.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
