# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	fcl
.if !defined(FCL_BUILDLINK3_MK)
FCL_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.fcl+=	fcl>=0.7.0
BUILDLINK_PKGSRCDIR.fcl?=	../../local-robotics/fcl
BUILDLINK_CONTENTS_FILTER.fcl=	${EGREP} '^(include|lib|share)/'
.include "../../math/eigen3/buildlink3.mk"
.include "../../local-robotics/libccd/buildlink3.mk"
.include "../../local-robotics/octomap/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-fcl
