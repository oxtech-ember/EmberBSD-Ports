# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	octomap-msgs

.if !defined(OCTOMAP_MSGS_BUILDLINK3_MK)
OCTOMAP_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.octomap-msgs+=	octomap-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.octomap-msgs?=	../../local-robotics/octomap-msgs
BUILDLINK_CONTENTS_FILTER.octomap-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/octomap/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-octomap-msgs
