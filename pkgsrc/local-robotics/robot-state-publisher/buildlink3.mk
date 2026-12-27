# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	robot-state-publisher

.if !defined(ROBOT_STATE_PUBLISHER_BUILDLINK3_MK)
ROBOT_STATE_PUBLISHER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.robot-state-publisher+=	robot-state-publisher-[0-9]*
BUILDLINK_PKGSRCDIR.robot-state-publisher?=	../../local-robotics/robot-state-publisher
BUILDLINK_CONTENTS_FILTER.robot-state-publisher=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../local-robotics/kdl-parser/buildlink3.mk"
.include "../../devel/orocos-kdl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-robot-state-publisher
