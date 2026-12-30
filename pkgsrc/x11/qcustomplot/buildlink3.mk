# $NetBSD$

BUILDLINK_TREE+=	qcustomplot

.if !defined(QCUSTOMPLOT_BUILDLINK3_MK)
QCUSTOMPLOT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qcustomplot+=	qcustomplot>=2.1.2
BUILDLINK_PKGSRCDIR.qcustomplot?=	../../x11/qcustomplot

.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-qcustomplot
