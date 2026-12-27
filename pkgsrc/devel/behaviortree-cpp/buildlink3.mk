# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	behaviortree-cpp

.if !defined(BEHAVIORTREE_CPP_BUILDLINK3_MK)
BEHAVIORTREE_CPP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.behaviortree-cpp+=	behaviortree-cpp>=4.11.2
BUILDLINK_ABI_DEPENDS.behaviortree-cpp+=	behaviortree-cpp>=4.11.2
BUILDLINK_PKGSRCDIR.behaviortree-cpp?=	../../devel/behaviortree-cpp
BUILDLINK_CONTENTS_FILTER.behaviortree-cpp=	${EGREP} '^(include|lib|share)/'

# Public headers use all three providers; the library also links to tinyxml2.
BUILDLINK_DEPMETHOD.magic_enum=	full
.include "../../devel/flatbuffers/buildlink3.mk"
.include "../../devel/magic_enum/buildlink3.mk"
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-behaviortree-cpp
