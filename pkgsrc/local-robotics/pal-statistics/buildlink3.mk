# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	pal-statistics

.if !defined(PAL_STATISTICS_BUILDLINK3_MK)
PAL_STATISTICS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.pal-statistics+=	pal-statistics-[0-9]*
BUILDLINK_PKGSRCDIR.pal-statistics?=	../../local-robotics/pal-statistics
BUILDLINK_CONTENTS_FILTER.pal-statistics=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-pal-statistics
