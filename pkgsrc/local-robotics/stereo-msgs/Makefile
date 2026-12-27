# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
.include "../common-interfaces/Makefile.common"
PKGNAME=	stereo-msgs-${DISTNAME:C/^.*-//}
COMMENT=	Stereo disparity interfaces for ROS 2

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	stereo_msgs
ROS_LICENSE=	stereo_msgs/LICENSE

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
