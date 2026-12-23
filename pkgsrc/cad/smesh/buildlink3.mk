# $NetBSD$

BUILDLINK_TREE+=	smesh

.if !defined(SMESH_BUILDLINK3_MK)
SMESH_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.smesh+=	smesh>=9.16.0.0
BUILDLINK_PKGSRCDIR.smesh?=	../../cad/smesh
BUILDLINK_INCDIRS.smesh+=	include/smesh
BUILDLINK_LIBDIRS.smesh+=	lib
BUILDLINK_FILES.smesh+=	include/smesh/*
BUILDLINK_FILES.smesh+=	lib/libSMESH.so*
BUILDLINK_FILES.smesh+=	lib/cmake/SMESH/*

.include "../../cad/occt/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../graphics/vtk/buildlink3.mk"
.include "../../parallel/threadingbuildingblocks/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-smesh
