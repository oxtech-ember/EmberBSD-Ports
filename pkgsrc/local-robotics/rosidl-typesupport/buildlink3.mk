# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rosidl-typesupport

.if !defined(ROSIDL_TYPESUPPORT_BUILDLINK3_MK)
ROSIDL_TYPESUPPORT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rosidl-typesupport+=	rosidl-typesupport-[0-9]*
BUILDLINK_PKGSRCDIR.rosidl-typesupport?=	../../local-robotics/rosidl-typesupport
BUILDLINK_CONTENTS_FILTER.rosidl-typesupport=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rosidl-runtime/buildlink3.mk"
.include "../../local-robotics/rcpputils/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rosidl-typesupport
