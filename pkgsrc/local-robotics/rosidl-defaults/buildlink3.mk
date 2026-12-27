# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rosidl-defaults

.if !defined(ROSIDL_DEFAULTS_BUILDLINK3_MK)
ROSIDL_DEFAULTS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rosidl-defaults+=	rosidl-defaults-[0-9]*
BUILDLINK_PKGSRCDIR.rosidl-defaults?=	../../local-robotics/rosidl-defaults
BUILDLINK_CONTENTS_FILTER.rosidl-defaults=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rosidl-core/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rosidl-defaults
