# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	pointcloud-to-laserscan

.if !defined(POINTCLOUD_TO_LASERSCAN_BUILDLINK3_MK)
POINTCLOUD_TO_LASERSCAN_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.pointcloud-to-laserscan+=	pointcloud-to-laserscan-[0-9]*
BUILDLINK_PKGSRCDIR.pointcloud-to-laserscan?=	../../local-robotics/pointcloud-to-laserscan
BUILDLINK_CONTENTS_FILTER.pointcloud-to-laserscan=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/laser-geometry/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-pointcloud-to-laserscan
