# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	cv-bridge

.if !defined(CV_BRIDGE_BUILDLINK3_MK)
CV_BRIDGE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.cv-bridge+=	cv-bridge>=4.1.0
BUILDLINK_PKGSRCDIR.cv-bridge?=	../../local-robotics/cv-bridge
BUILDLINK_CONTENTS_FILTER.cv-bridge=	${EGREP} '^(include|lib|share)/'

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcpputils/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-cv-bridge
