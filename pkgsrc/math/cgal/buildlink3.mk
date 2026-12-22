BUILDLINK_TREE+=	cgal

.if !defined(CGAL_BUILDLINK3_MK)
CGAL_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.cgal+=	cgal>=6.2.1
BUILDLINK_PKGSRCDIR.cgal?=	../../math/cgal
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/gmp/buildlink3.mk"
.include "../../math/mpfr/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-cgal
