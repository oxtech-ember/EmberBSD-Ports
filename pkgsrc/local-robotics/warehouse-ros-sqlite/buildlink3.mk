# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	warehouse-ros-sqlite

.if !defined(WAREHOUSE_ROS_SQLITE_BUILDLINK3_MK)
WAREHOUSE_ROS_SQLITE_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.warehouse-ros-sqlite+=	warehouse-ros-sqlite-[0-9]*
BUILDLINK_PKGSRCDIR.warehouse-ros-sqlite?=	../../local-robotics/warehouse-ros-sqlite
BUILDLINK_CONTENTS_FILTER.warehouse-ros-sqlite=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/warehouse-ros/buildlink3.mk"
.include "../../local-robotics/class-loader/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-warehouse-ros-sqlite
