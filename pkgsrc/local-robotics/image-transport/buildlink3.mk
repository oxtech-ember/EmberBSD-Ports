# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	image-transport

.if !defined(IMAGE_TRANSPORT_BUILDLINK3_MK)
IMAGE_TRANSPORT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.image-transport+=	image-transport>=6.4.11
BUILDLINK_PKGSRCDIR.image-transport?=	../../local-robotics/image-transport
BUILDLINK_CONTENTS_FILTER.image-transport=	${EGREP} '^(include|lib|share)/'

.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-image-transport
