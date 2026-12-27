# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	resource-retriever

.if !defined(RESOURCE_RETRIEVER_BUILDLINK3_MK)
RESOURCE_RETRIEVER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.resource-retriever+=	resource-retriever-[0-9]*
BUILDLINK_PKGSRCDIR.resource-retriever?=	../../local-robotics/resource-retriever
BUILDLINK_CONTENTS_FILTER.resource-retriever=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-resource-retriever
