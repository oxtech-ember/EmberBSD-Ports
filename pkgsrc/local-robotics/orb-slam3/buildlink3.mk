# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	orb-slam3

.if !defined(ORB_SLAM3_BUILDLINK3_MK)
ORB_SLAM3_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.orb-slam3+=	orb-slam3>=1.0.0
BUILDLINK_PKGSRCDIR.orb-slam3?=	../../local-robotics/orb-slam3

.include "../../devel/boost-libs/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-orb-slam3
