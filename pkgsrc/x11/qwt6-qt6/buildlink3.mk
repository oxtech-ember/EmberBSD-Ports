# $NetBSD$

BUILDLINK_TREE+=	qwt6-qt6

.if !defined(QWT6_QT6_BUILDLINK3_MK)
QWT6_QT6_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qwt6-qt6+=	qwt6-qt6>=6.3.0
BUILDLINK_PKGSRCDIR.qwt6-qt6?=		../../x11/qwt6-qt6

QWT_DIR=	${BUILDLINK_DIR}/qwt-6.3.0-qt6
BUILDLINK_FNAME_TRANSFORM.qwt6-qt6+=	-e 's|qwt-6.3.0-qt6/lib/pkgconfig/|lib/pkgconfig/|'

BUILDLINK_INCDIRS.qwt6-qt6+=	qwt-6.3.0-qt6/include
BUILDLINK_LIBDIRS.qwt6-qt6+=	qwt-6.3.0-qt6/lib
BUILDLINK_RPATHDIRS.qwt6-qt6+=	qwt-6.3.0-qt6/lib

.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.endif # QWT6_QT6_BUILDLINK3_MK

BUILDLINK_TREE+=	-qwt6-qt6
