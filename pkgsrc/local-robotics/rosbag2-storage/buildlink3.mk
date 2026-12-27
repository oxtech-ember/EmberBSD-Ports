# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rosbag2-storage

.if !defined(ROSBAG2_STORAGE_BUILDLINK3_MK)
ROSBAG2_STORAGE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rosbag2-storage+=	rosbag2-storage-[0-9]*
BUILDLINK_PKGSRCDIR.rosbag2-storage?=	../../local-robotics/rosbag2-storage
BUILDLINK_CONTENTS_FILTER.rosbag2-storage=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcutils/buildlink3.mk"
.include "../../local-robotics/rmw/buildlink3.mk"
.include "../../textproc/yaml-cpp/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rosbag2-storage
