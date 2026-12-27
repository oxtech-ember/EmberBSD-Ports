# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rmw

.if !defined(RMW_BUILDLINK3_MK)
RMW_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rmw+=	rmw-[0-9]*
BUILDLINK_PKGSRCDIR.rmw?=	../../local-robotics/rmw
BUILDLINK_CONTENTS_FILTER.rmw=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rosidl-dynamic-typesupport/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rmw
