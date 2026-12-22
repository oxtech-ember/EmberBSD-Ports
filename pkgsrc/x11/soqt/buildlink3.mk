# $NetBSD$

BUILDLINK_TREE+=	soqt

.if !defined(SOQT_BUILDLINK3_MK)
SOQT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.soqt+=	soqt>=1.6.4nb1
BUILDLINK_PKGSRCDIR.soqt?=	../../x11/soqt

.include "../../graphics/coin3d/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXi/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-soqt
