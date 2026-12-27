# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	depth-image-proc
.if !defined(DEPTH_IMAGE_PROC_BUILDLINK3_MK)
DEPTH_IMAGE_PROC_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.depth-image-proc+=	depth-image-proc-[0-9]*
BUILDLINK_PKGSRCDIR.depth-image-proc?=	../../local-robotics/depth-image-proc
BUILDLINK_CONTENTS_FILTER.depth-image-proc=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/class-loader/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/cv-bridge/buildlink3.mk"
.include "../../local-robotics/image-geometry/buildlink3.mk"
.include "../../local-robotics/image-proc/buildlink3.mk"
.include "../../local-robotics/image-transport/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/stereo-msgs/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-depth-image-proc
