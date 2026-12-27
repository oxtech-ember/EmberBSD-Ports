# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	message-filters

.if !defined(MESSAGE_FILTERS_BUILDLINK3_MK)
MESSAGE_FILTERS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.message-filters+=	message-filters-[0-9]*
BUILDLINK_PKGSRCDIR.message-filters?=	../../local-robotics/message-filters
BUILDLINK_CONTENTS_FILTER.message-filters=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-message-filters
