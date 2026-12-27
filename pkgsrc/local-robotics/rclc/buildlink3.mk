# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rclc

.if !defined(RCLC_BUILDLINK3_MK)
RCLC_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rclc+=	rclc-[0-9]*
BUILDLINK_PKGSRCDIR.rclc?=	../../local-robotics/rclc
BUILDLINK_CONTENTS_FILTER.rclc=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rcl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rclc
