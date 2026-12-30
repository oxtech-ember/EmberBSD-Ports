# $NetBSD$

BUILDLINK_TREE+=	qhexedit2

.if !defined(QHEXEDIT2_BUILDLINK3_MK)
QHEXEDIT2_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qhexedit2+=	qhexedit2>=0.9.0
BUILDLINK_PKGSRCDIR.qhexedit2?=	../../x11/qhexedit2

.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-qhexedit2
