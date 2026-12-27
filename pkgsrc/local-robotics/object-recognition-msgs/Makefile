# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	object_recognition_msgs-2.0.0
PKGNAME=	object-recognition-msgs-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/wg-perception/object_recognition_msgs/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/wg-perception/object_recognition_msgs
COMMENT=	ROS 2 object recognition messages
# Keep the packages local until the BSD terms for the interfaces are resolved.
NO_BIN_ON_FTP=	Unconfirmed BSD variant for object_recognition_msgs
NO_BIN_ON_CDROM=	${NO_BIN_ON_FTP}
LICENSE=	modified-bsd

post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	.

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
