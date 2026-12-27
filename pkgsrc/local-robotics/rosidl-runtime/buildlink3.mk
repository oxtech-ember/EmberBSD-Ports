# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rosidl-runtime

.if !defined(ROSIDL_RUNTIME_BUILDLINK3_MK)
ROSIDL_RUNTIME_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rosidl-runtime+=	rosidl-runtime-[0-9]*
BUILDLINK_PKGSRCDIR.rosidl-runtime?=	../../local-robotics/rosidl-runtime
BUILDLINK_CONTENTS_FILTER.rosidl-runtime=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rcutils/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rosidl-runtime
