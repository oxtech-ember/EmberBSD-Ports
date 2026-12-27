# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	apriltag

.if !defined(APRILTAG_BUILDLINK3_MK)
APRILTAG_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.apriltag+=	apriltag>=3.4.5
BUILDLINK_PKGSRCDIR.apriltag?=	../../local-robotics/apriltag
BUILDLINK_CONTENTS_FILTER.apriltag=	${EGREP} '^(include|lib)/'

.endif

BUILDLINK_TREE+=	-apriltag
