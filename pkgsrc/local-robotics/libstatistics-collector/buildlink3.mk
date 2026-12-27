# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	libstatistics-collector

.if !defined(LIBSTATISTICS_COLLECTOR_BUILDLINK3_MK)
LIBSTATISTICS_COLLECTOR_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libstatistics-collector+=	libstatistics-collector-[0-9]*
BUILDLINK_PKGSRCDIR.libstatistics-collector?=	../../local-robotics/libstatistics-collector
BUILDLINK_CONTENTS_FILTER.libstatistics-collector=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rcl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-libstatistics-collector
