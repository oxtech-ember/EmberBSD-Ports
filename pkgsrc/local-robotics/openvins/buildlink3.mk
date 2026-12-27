BUILDLINK_TREE+= openvins

.if !defined(OPENVINS_BUILDLINK3_MK)
OPENVINS_BUILDLINK3_MK=

BUILDLINK_API_DEPENDS.openvins+= openvins>=2.7
BUILDLINK_ABI_DEPENDS.openvins+= openvins-2.7{,nb*}
BUILDLINK_PKGSRCDIR.openvins?= ../../local-robotics/openvins

.include "../../math/eigen3/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../math/ceres-solver/buildlink3.mk"
.endif

BUILDLINK_TREE+= -openvins
