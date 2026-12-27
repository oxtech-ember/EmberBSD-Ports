# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	control-msgs

.if !defined(CONTROL_MSGS_BUILDLINK3_MK)
CONTROL_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.control-msgs+=	control-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.control-msgs?=	../../local-robotics/control-msgs
BUILDLINK_CONTENTS_FILTER.control-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-control-msgs
