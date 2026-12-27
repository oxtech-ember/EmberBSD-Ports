# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rclcpp

.if !defined(RCLCPP_BUILDLINK3_MK)
RCLCPP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rclcpp+=	rclcpp-[0-9]*
BUILDLINK_PKGSRCDIR.rclcpp?=	../../local-robotics/rclcpp
BUILDLINK_CONTENTS_FILTER.rclcpp=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/libstatistics-collector/buildlink3.mk"
.include "../../local-robotics/class-loader/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rclcpp
