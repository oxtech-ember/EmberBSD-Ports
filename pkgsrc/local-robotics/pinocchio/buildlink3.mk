# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	pinocchio
.if !defined(PINOCCHIO_BUILDLINK3_MK)
PINOCCHIO_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.pinocchio+=	pinocchio>=4.2.0
BUILDLINK_PKGSRCDIR.pinocchio?=	../../local-robotics/pinocchio
BUILDLINK_CONTENTS_FILTER.pinocchio=	${EGREP} '^(include|lib|share)/'
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../local-robotics/urdfdom_headers/buildlink3.mk"
.include "../../local-robotics/urdfdom/buildlink3.mk"
.include "../../local-robotics/jrl-cmakemodules/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-pinocchio
