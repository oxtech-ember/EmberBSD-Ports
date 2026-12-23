BUILDLINK_TREE+=	ceres-solver

.if !defined(CERES_SOLVER_BUILDLINK3_MK)
CERES_SOLVER_BUILDLINK3_MK=

BUILDLINK_API_DEPENDS.ceres-solver+=	ceres-solver>=2.2.0
BUILDLINK_PKGSRCDIR.ceres-solver?=	../../math/ceres-solver

.include "../../devel/gflags/buildlink3.mk"
.include "../../devel/google-glog/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-ceres-solver
