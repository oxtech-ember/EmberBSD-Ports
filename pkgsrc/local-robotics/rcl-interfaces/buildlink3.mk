# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rcl-interfaces

.if !defined(RCL_INTERFACES_BUILDLINK3_MK)
RCL_INTERFACES_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rcl-interfaces+=	rcl-interfaces-[0-9]*
BUILDLINK_PKGSRCDIR.rcl-interfaces?=	../../local-robotics/rcl-interfaces
BUILDLINK_CONTENTS_FILTER.rcl-interfaces=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/unique-identifier-msgs/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rcl-interfaces
