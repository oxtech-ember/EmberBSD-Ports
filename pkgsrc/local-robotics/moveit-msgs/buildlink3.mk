# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	moveit-msgs

.if !defined(MOVEIT_MSGS_BUILDLINK3_MK)
MOVEIT_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.moveit-msgs+=	moveit-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.moveit-msgs?=	../../local-robotics/moveit-msgs
BUILDLINK_CONTENTS_FILTER.moveit-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../../local-robotics/octomap-msgs/buildlink3.mk"
.include "../../local-robotics/object-recognition-msgs/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-moveit-msgs
