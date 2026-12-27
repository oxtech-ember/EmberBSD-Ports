# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rcl

.if !defined(RCL_BUILDLINK3_MK)
RCL_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rcl+=	rcl-[0-9]*
BUILDLINK_PKGSRCDIR.rcl?=	../../local-robotics/rcl
BUILDLINK_CONTENTS_FILTER.rcl=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.include "../../local-robotics/rcl-logging/buildlink3.mk"
.include "../../local-robotics/rmw-implementation/buildlink3.mk"
.include "../../local-robotics/libyaml-vendor/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rcl
