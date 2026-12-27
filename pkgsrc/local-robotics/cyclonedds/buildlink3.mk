# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	cyclonedds

.if !defined(CYCLONEDDS_BUILDLINK3_MK)
CYCLONEDDS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.cyclonedds+=	cyclonedds-[0-9]*
BUILDLINK_PKGSRCDIR.cyclonedds?=	../../local-robotics/cyclonedds
BUILDLINK_CONTENTS_FILTER.cyclonedds=	${EGREP} '^(include|lib|share)/'
.include "../../security/openssl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-cyclonedds
