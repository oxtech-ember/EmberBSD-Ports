# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	darts-clone

.if !defined(DARTS_CLONE_BUILDLINK3_MK)
DARTS_CLONE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.darts-clone+=	darts-clone>=0.32h
BUILDLINK_PKGSRCDIR.darts-clone?=	../../devel/darts-clone
BUILDLINK_DEPMETHOD.darts-clone?=	build
.endif

BUILDLINK_TREE+=	-darts-clone
