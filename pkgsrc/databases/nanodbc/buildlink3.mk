# $NetBSD$
BUILDLINK_TREE+= nanodbc
.if !defined(NANODBC_BUILDLINK3_MK)
NANODBC_BUILDLINK3_MK:=
.include "../../mk/bsd.fast.prefs.mk"
BUILDLINK_API_DEPENDS.nanodbc+= nanodbc>=3.0.8
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
BUILDLINK_ABI_DEPENDS.nanodbc+= nanodbc>=3.0.8nb3
.endif
BUILDLINK_PKGSRCDIR.nanodbc?= ../../databases/nanodbc
.include "../../databases/unixodbc/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.endif
BUILDLINK_TREE+= -nanodbc
