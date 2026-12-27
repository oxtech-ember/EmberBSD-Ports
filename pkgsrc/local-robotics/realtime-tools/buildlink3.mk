# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	realtime-tools

.if !defined(REALTIME_TOOLS_BUILDLINK3_MK)
REALTIME_TOOLS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.realtime-tools+=	realtime-tools-[0-9]*
BUILDLINK_PKGSRCDIR.realtime-tools?=	../../local-robotics/realtime-tools
BUILDLINK_CONTENTS_FILTER.realtime-tools=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ros2-control-cmake/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-realtime-tools
