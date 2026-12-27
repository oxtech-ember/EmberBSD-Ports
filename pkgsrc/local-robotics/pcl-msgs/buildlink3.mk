# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	pcl-msgs

.if !defined(PCL_MSGS_BUILDLINK3_MK)
PCL_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.pcl-msgs+=	pcl-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.pcl-msgs?=	../../local-robotics/pcl-msgs
BUILDLINK_CONTENTS_FILTER.pcl-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-pcl-msgs
