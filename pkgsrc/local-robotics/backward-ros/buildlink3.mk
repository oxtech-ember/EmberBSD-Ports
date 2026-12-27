# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	backward-ros

.if !defined(BACKWARD_ROS_BUILDLINK3_MK)
BACKWARD_ROS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.backward-ros+=	backward-ros-[0-9]*
BUILDLINK_PKGSRCDIR.backward-ros?=	../../local-robotics/backward-ros
BUILDLINK_CONTENTS_FILTER.backward-ros=	${EGREP} '^(include|lib|share)/'
.endif

BUILDLINK_TREE+=	-backward-ros
