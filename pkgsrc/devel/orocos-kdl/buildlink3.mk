BUILDLINK_TREE+=	orocos-kdl

.if !defined(OROCOS_KDL_BUILDLINK3_MK)
OROCOS_KDL_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.orocos-kdl+=	orocos-kdl>=1.5.4
BUILDLINK_ABI_DEPENDS.orocos-kdl+=	orocos-kdl>=1.5.4
BUILDLINK_PKGSRCDIR.orocos-kdl?=	../../devel/orocos-kdl
BUILDLINK_FILES.orocos-kdl+=	include/kdl/*
BUILDLINK_FILES.orocos-kdl+=	lib/liborocos-kdl.so*
BUILDLINK_FILES.orocos-kdl+=	lib/pkgconfig/orocos-kdl.pc
BUILDLINK_FILES.orocos-kdl+=	share/orocos_kdl/cmake/*

.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-orocos-kdl
