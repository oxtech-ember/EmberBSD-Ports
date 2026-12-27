# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rcl-logging

.if !defined(RCL_LOGGING_BUILDLINK3_MK)
RCL_LOGGING_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rcl-logging+=	rcl-logging-[0-9]*
BUILDLINK_PKGSRCDIR.rcl-logging?=	../../local-robotics/rcl-logging
BUILDLINK_CONTENTS_FILTER.rcl-logging=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rcutils/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rcl-logging
