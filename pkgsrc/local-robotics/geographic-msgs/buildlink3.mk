# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	geographic-msgs

.if !defined(GEOGRAPHIC_MSGS_BUILDLINK3_MK)
GEOGRAPHIC_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.geographic-msgs+=	geographic-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.geographic-msgs?=	../../local-robotics/geographic-msgs
BUILDLINK_CONTENTS_FILTER.geographic-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-geographic-msgs
