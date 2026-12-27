# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	tf2

.if !defined(TF2_BUILDLINK3_MK)
TF2_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.tf2+=	tf2-[0-9]*
BUILDLINK_PKGSRCDIR.tf2?=	../../local-robotics/tf2
BUILDLINK_CONTENTS_FILTER.tf2=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/orocos-kdl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-tf2
