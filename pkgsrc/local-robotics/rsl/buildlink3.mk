# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rsl
.if !defined(RSL_BUILDLINK3_MK)
RSL_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.rsl+=	rsl>=1.3.0
BUILDLINK_ABI_DEPENDS.rsl+=	rsl>=1.3.0
BUILDLINK_PKGSRCDIR.rsl?=	../../local-robotics/rsl
BUILDLINK_CONTENTS_FILTER.rsl=	${EGREP} '^(include|lib|share)/'
.include "../../math/eigen3/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../devel/tcb-span/buildlink3.mk"
.include "../../devel/tl-expected/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-rsl
