# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# LOCAL-ONLY REVIEW: license attribution unresolved.
BUILDLINK_TREE+=	object-recognition-msgs

.if !defined(OBJECT_RECOGNITION_MSGS_BUILDLINK3_MK)
OBJECT_RECOGNITION_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.object-recognition-msgs+=	object-recognition-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.object-recognition-msgs?=	../../local-robotics/object-recognition-msgs
BUILDLINK_CONTENTS_FILTER.object-recognition-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-object-recognition-msgs
