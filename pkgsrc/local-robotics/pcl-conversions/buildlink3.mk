# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	pcl-conversions

.if !defined(PCL_CONVERSIONS_BUILDLINK3_MK)
PCL_CONVERSIONS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.pcl-conversions+=	pcl-conversions-[0-9]*
BUILDLINK_PKGSRCDIR.pcl-conversions?=	../../local-robotics/pcl-conversions
BUILDLINK_CONTENTS_FILTER.pcl-conversions=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pcl-msgs/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../graphics/pcl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-pcl-conversions
