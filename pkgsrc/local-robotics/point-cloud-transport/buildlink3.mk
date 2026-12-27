# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	point-cloud-transport

.if !defined(POINT_CLOUD_TRANSPORT_BUILDLINK3_MK)
POINT_CLOUD_TRANSPORT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.point-cloud-transport+=	point-cloud-transport-[0-9]*
BUILDLINK_PKGSRCDIR.point-cloud-transport?=	../../local-robotics/point-cloud-transport
BUILDLINK_CONTENTS_FILTER.point-cloud-transport=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcpputils/buildlink3.mk"
.include "../../local-robotics/rmw/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-point-cloud-transport
