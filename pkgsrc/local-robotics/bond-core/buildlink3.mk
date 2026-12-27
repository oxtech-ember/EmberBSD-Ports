# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	bond-core

.if !defined(BOND_CORE_BUILDLINK3_MK)
BOND_CORE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.bond-core+=	bond-core-[0-9]*
BUILDLINK_PKGSRCDIR.bond-core?=	../../local-robotics/bond-core
BUILDLINK_CONTENTS_FILTER.bond-core=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../../devel/libuuid/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-bond-core
