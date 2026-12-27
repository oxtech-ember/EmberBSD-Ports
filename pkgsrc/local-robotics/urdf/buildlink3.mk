# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	urdf

.if !defined(URDF_BUILDLINK3_MK)
URDF_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.urdf+=	urdf-[0-9]*
BUILDLINK_PKGSRCDIR.urdf?=	../../local-robotics/urdf
BUILDLINK_CONTENTS_FILTER.urdf=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/urdfdom/buildlink3.mk"
.include "../../local-robotics/urdfdom_headers/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-urdf
