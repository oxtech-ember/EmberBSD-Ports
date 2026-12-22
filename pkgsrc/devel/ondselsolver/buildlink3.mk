# $NetBSD$

BUILDLINK_TREE+=	ondselsolver

.if !defined(ONDSELSOLVER_BUILDLINK3_MK)
ONDSELSOLVER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ondselsolver+=	ondselsolver>=1.0.1.20260919
BUILDLINK_PKGSRCDIR.ondselsolver?=	../../devel/ondselsolver
BUILDLINK_INCDIRS.ondselsolver+=	include
BUILDLINK_LIBDIRS.ondselsolver+=	lib
BUILDLINK_FILES.ondselsolver+=	include/OndselSolver/*.h
BUILDLINK_FILES.ondselsolver+=	lib/libOndselSolver.so*
BUILDLINK_FILES.ondselsolver+=	lib/cmake/OndselSolver/OndselSolverConfig.cmake
BUILDLINK_FILES.ondselsolver+=	share/pkgconfig/OndselSolver.pc

.endif # ONDSELSOLVER_BUILDLINK3_MK

BUILDLINK_TREE+=	-ondselsolver
