# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rosidl-dynamic-typesupport

.if !defined(ROSIDL_DYNAMIC_TYPESUPPORT_BUILDLINK3_MK)
ROSIDL_DYNAMIC_TYPESUPPORT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rosidl-dynamic-typesupport+=	rosidl-dynamic-typesupport-[0-9]*
BUILDLINK_PKGSRCDIR.rosidl-dynamic-typesupport?=	../../local-robotics/rosidl-dynamic-typesupport
BUILDLINK_CONTENTS_FILTER.rosidl-dynamic-typesupport=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rosidl-runtime/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rosidl-dynamic-typesupport
