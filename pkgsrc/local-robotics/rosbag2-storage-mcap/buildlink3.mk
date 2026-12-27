# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rosbag2-storage-mcap

.if !defined(ROSBAG2_STORAGE_MCAP_BUILDLINK3_MK)
ROSBAG2_STORAGE_MCAP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rosbag2-storage-mcap+=	rosbag2-storage-mcap-[0-9]*
BUILDLINK_PKGSRCDIR.rosbag2-storage-mcap?=	../../local-robotics/rosbag2-storage-mcap
BUILDLINK_CONTENTS_FILTER.rosbag2-storage-mcap=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../local-robotics/mcap-cpp/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rcutils/buildlink3.mk"
.include "../../local-robotics/rosbag2-storage/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rosbag2-storage-mcap
