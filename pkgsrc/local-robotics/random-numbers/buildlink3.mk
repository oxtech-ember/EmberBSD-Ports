# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	random-numbers

.if !defined(RANDOM_NUMBERS_BUILDLINK3_MK)
RANDOM_NUMBERS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.random-numbers+=	random-numbers-[0-9]*
BUILDLINK_PKGSRCDIR.random-numbers?=	../../local-robotics/random-numbers
BUILDLINK_CONTENTS_FILTER.random-numbers=	${EGREP} '^(include|lib|share)/'
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-random-numbers
