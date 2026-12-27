# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	ompl
.if !defined(OMPL_BUILDLINK3_MK)
OMPL_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.ompl+=	ompl>=2.0.3
BUILDLINK_ABI_DEPENDS.ompl+=	ompl-2.0.3{,nb*}
BUILDLINK_PKGSRCDIR.ompl?=	../../local-robotics/ompl
BUILDLINK_FILES.ompl+=	share/ompl/cmake/*.cmake
USE_CXX_FEATURES+=	c++17
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-ompl
