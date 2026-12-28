BUILDLINK_TREE+=	libxmlmm

.if !defined(LIBXMLMM_BUILDLINK3_MK)
LIBXMLMM_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libxmlmm+=	libxmlmm>=1.0.0
BUILDLINK_PKGSRCDIR.libxmlmm?=	../../devel/libxmlmm
BUILDLINK_INCDIRS.libxmlmm+=	include/libxmlmm/libxmlmm

.include "../../textproc/libxml2/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-libxmlmm
