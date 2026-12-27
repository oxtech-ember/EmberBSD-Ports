# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	srdfdom

.if !defined(SRDFDOM_BUILDLINK3_MK)
SRDFDOM_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.srdfdom+=	srdfdom-[0-9]*
BUILDLINK_PKGSRCDIR.srdfdom?=	../../local-robotics/srdfdom
BUILDLINK_CONTENTS_FILTER.srdfdom=	${EGREP} '^(include|lib|share)/'
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../net/console_bridge/buildlink3.mk"
.include "../../local-robotics/urdf/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-srdfdom
