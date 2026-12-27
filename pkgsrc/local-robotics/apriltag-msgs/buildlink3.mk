# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	apriltag-msgs

.if !defined(APRILTAG_MSGS_BUILDLINK3_MK)
APRILTAG_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.apriltag-msgs+=	apriltag-msgs>=2.0.2
BUILDLINK_PKGSRCDIR.apriltag-msgs?=	../../local-robotics/apriltag-msgs
BUILDLINK_CONTENTS_FILTER.apriltag-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"

.endif

BUILDLINK_TREE+=	-apriltag-msgs
