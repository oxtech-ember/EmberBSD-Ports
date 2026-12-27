# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rosidl-core

.if !defined(ROSIDL_CORE_BUILDLINK3_MK)
ROSIDL_CORE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rosidl-core+=	rosidl-core-[0-9]*
BUILDLINK_PKGSRCDIR.rosidl-core?=	../../local-robotics/rosidl-core
BUILDLINK_CONTENTS_FILTER.rosidl-core=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rosidl-typesupport/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rosidl-core
