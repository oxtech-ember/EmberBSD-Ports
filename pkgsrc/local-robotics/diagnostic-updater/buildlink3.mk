# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	diagnostic-updater

.if !defined(DIAGNOSTIC_UPDATER_BUILDLINK3_MK)
DIAGNOSTIC_UPDATER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.diagnostic-updater+=	diagnostic-updater-[0-9]*
BUILDLINK_PKGSRCDIR.diagnostic-updater?=	../../local-robotics/diagnostic-updater
BUILDLINK_CONTENTS_FILTER.diagnostic-updater=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-diagnostic-updater
