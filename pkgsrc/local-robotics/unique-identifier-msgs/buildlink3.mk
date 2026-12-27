# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	unique-identifier-msgs

.if !defined(UNIQUE_IDENTIFIER_MSGS_BUILDLINK3_MK)
UNIQUE_IDENTIFIER_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.unique-identifier-msgs+=	unique-identifier-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.unique-identifier-msgs?=	../../local-robotics/unique-identifier-msgs
BUILDLINK_CONTENTS_FILTER.unique-identifier-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rosidl-core/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-unique-identifier-msgs
