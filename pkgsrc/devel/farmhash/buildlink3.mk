# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	farmhash

.if !defined(FARMHASH_BUILDLINK3_MK)
FARMHASH_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.farmhash+=	farmhash-source>=0.0.20260605
BUILDLINK_PKGSRCDIR.farmhash?=	../../devel/farmhash
BUILDLINK_DEPMETHOD.farmhash?=	build
BUILDLINK_CONTENTS_FILTER.farmhash=	${GREP} '^share/farmhash-source/'
.endif

BUILDLINK_TREE+=	-farmhash
