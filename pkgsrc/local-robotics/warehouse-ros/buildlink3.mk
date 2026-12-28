# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	warehouse-ros

.if !defined(WAREHOUSE_ROS_BUILDLINK3_MK)
WAREHOUSE_ROS_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.warehouse-ros+=	warehouse-ros-[0-9]*
BUILDLINK_PKGSRCDIR.warehouse-ros?=	../../local-robotics/warehouse-ros
BUILDLINK_CONTENTS_FILTER.warehouse-ros=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-warehouse-ros
