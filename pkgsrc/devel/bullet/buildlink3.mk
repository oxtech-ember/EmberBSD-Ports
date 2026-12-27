# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	bullet

.if !defined(BULLET_BUILDLINK3_MK)
BULLET_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.bullet+=	bullet>=3.25
BUILDLINK_ABI_DEPENDS.bullet+=	bullet>=3.25
BUILDLINK_PKGSRCDIR.bullet?=	../../devel/bullet
BUILDLINK_CONTENTS_FILTER.bullet=	${EGREP} '^(include|lib|share)/'

.endif # BULLET_BUILDLINK3_MK

BUILDLINK_TREE+=	-bullet
