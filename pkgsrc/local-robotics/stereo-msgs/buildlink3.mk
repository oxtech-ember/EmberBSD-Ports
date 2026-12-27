# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	stereo-msgs

.if !defined(STEREO_MSGS_BUILDLINK3_MK)
STEREO_MSGS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.stereo-msgs+=	stereo-msgs-[0-9]*
BUILDLINK_PKGSRCDIR.stereo-msgs?=	../../local-robotics/stereo-msgs
BUILDLINK_CONTENTS_FILTER.stereo-msgs=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-stereo-msgs
