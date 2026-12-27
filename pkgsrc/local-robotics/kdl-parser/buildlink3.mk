# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	kdl-parser

.if !defined(KDL_PARSER_BUILDLINK3_MK)
KDL_PARSER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.kdl-parser+=	kdl-parser-[0-9]*
BUILDLINK_PKGSRCDIR.kdl-parser?=	../../local-robotics/kdl-parser
BUILDLINK_CONTENTS_FILTER.kdl-parser=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/urdf/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/orocos-kdl/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-kdl-parser
