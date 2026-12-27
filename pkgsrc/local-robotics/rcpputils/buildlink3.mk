# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	rcpputils

.if !defined(RCPPUTILS_BUILDLINK3_MK)
RCPPUTILS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.rcpputils+=	rcpputils-[0-9]*
BUILDLINK_PKGSRCDIR.rcpputils?=	../../local-robotics/rcpputils
BUILDLINK_CONTENTS_FILTER.rcpputils=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rcutils/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-rcpputils
