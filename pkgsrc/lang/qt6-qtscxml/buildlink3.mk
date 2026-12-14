# $NetBSD: buildlink3.mk,v 1.20 2026/09/02 19:03:14 wiz Exp $

BUILDLINK_TREE+=	qt6-qtscxml

.if !defined(QT6_QTSCXML_BUILDLINK3_MK)
QT6_QTSCXML_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qtscxml+=	qt6-qtscxml>=6.12.1
BUILDLINK_ABI_DEPENDS.qt6-qtscxml?=	qt6-qtscxml>=6.12.1
BUILDLINK_PKGSRCDIR.qt6-qtscxml?=	../../lang/qt6-qtscxml
BUILDLINK_FILES.qt6-qtscxml+=	qt6/metatypes/qt6scxml*_metatypes.json
BUILDLINK_FILES.qt6-qtscxml+=	qt6/metatypes/qt6statemachine*_metatypes.json

.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# QT6_QTSCXML_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qtscxml
