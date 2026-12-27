# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rcutils

.if !defined(RCUTILS_BUILDLINK3_MK)
RCUTILS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rcutils+=	rcutils-[0-9]*
BUILDLINK_PKGSRCDIR.rcutils?=	../../local-robotics/rcutils
BUILDLINK_CONTENTS_FILTER.rcutils=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rcutils
