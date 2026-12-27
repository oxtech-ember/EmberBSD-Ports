# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
.include "../rosbag2-storage/Makefile.common"
PKGNAME=	rosbag2-storage-mcap-${DISTNAME:C/^.*-//}
PKGREVISION=	1
CATEGORIES=	devel

COMMENT=	MCAP storage plugin for ROS 2 bags

# Reject an incomplete MCAP implementation when the plugin links.
LDFLAGS.NetBSD+=	-Wl,-z,defs

ROS_MODULES+=	rosbag2_storage_mcap

.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../local-robotics/mcap-cpp/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rcutils/buildlink3.mk"
.include "../../local-robotics/rosbag2-storage/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
