# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	urdfdom
.if !defined(URDFDOM_BUILDLINK3_MK)
URDFDOM_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.urdfdom+=	urdfdom>=6.0.1
BUILDLINK_ABI_DEPENDS.urdfdom+=	urdfdom>=6.0.1
BUILDLINK_PKGSRCDIR.urdfdom?=	../../local-robotics/urdfdom
BUILDLINK_FILES.urdfdom+=	lib/urdfdom/cmake/*.cmake
BUILDLINK_API_DEPENDS.tinyxml2+=	tinyxml2>=11.0.0
USE_CXX_FEATURES+=	c++14
.include "../../local-robotics/urdfdom_headers/buildlink3.mk"
.include "../../net/console_bridge/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-urdfdom
