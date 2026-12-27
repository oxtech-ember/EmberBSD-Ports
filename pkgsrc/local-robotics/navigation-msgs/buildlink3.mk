# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	navigation-msgs

.if !defined(NAVIGATION_MSGS_BUILDLINK3_MK)
NAVIGATION_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.navigation-msgs+=	navigation-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.navigation-msgs?=	../../local-robotics/navigation-msgs
BUILDLINK_CONTENTS_FILTER.navigation-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-navigation-msgs
