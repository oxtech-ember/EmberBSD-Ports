# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	warehouse_ros_sqlite-1.0.9
PKGNAME=	warehouse-ros-sqlite-${DISTNAME:C/^.*-//}
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-planning/warehouse_ros_sqlite/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-planning/warehouse_ros_sqlite
COMMENT=	SQLite storage plugin for the ROS 2 warehouse
LICENSE=	modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/warehouse-ros/buildlink3.mk"
.include "../../local-robotics/class-loader/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
