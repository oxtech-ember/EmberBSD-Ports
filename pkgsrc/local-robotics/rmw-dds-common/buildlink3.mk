# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rmw-dds-common

.if !defined(RMW_DDS_COMMON_BUILDLINK3_MK)
RMW_DDS_COMMON_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rmw-dds-common+=	rmw-dds-common-[0-9]*
BUILDLINK_PKGSRCDIR.rmw-dds-common?=	../../local-robotics/rmw-dds-common
BUILDLINK_CONTENTS_FILTER.rmw-dds-common=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rmw/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rmw-dds-common
