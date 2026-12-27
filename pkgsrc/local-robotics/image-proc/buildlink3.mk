# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	image-proc
.if !defined(IMAGE_PROC_BUILDLINK3_MK)
IMAGE_PROC_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.image-proc+=	image-proc-[0-9]*
BUILDLINK_PKGSRCDIR.image-proc?=	../../local-robotics/image-proc
BUILDLINK_CONTENTS_FILTER.image-proc=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/image-geometry/buildlink3.mk"
.include "../../local-robotics/image-transport/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-image-proc
