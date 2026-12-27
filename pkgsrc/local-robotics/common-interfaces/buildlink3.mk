# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	common-interfaces

.if !defined(COMMON_INTERFACES_BUILDLINK3_MK)
COMMON_INTERFACES_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.common-interfaces+=	common-interfaces-[0-9]*
BUILDLINK_PKGSRCDIR.common-interfaces?=	../../local-robotics/common-interfaces
BUILDLINK_CONTENTS_FILTER.common-interfaces=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-common-interfaces
