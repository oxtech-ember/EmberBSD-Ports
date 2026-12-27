# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	angles

.if !defined(ANGLES_BUILDLINK3_MK)
ANGLES_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.angles+=	angles-[0-9]*
BUILDLINK_PKGSRCDIR.angles?=	../../local-robotics/angles
BUILDLINK_CONTENTS_FILTER.angles=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-angles
