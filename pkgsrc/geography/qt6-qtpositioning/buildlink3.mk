# $NetBSD: buildlink3.mk,v 1.20 2026/09/02 19:02:29 wiz Exp $

BUILDLINK_TREE+=	qt6-qtpositioning

.if !defined(QT6_QTPOSITIONING_BUILDLINK3_MK)
QT6_QTPOSITIONING_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qtpositioning+=	qt6-qtpositioning>=6.12.1
BUILDLINK_ABI_DEPENDS.qt6-qtpositioning+=	qt6-qtpositioning>=6.12.1
BUILDLINK_PKGSRCDIR.qt6-qtpositioning?=		../../geography/qt6-qtpositioning
# CMake needs the QML module and metatype files during consumer configuration.
BUILDLINK_FILES.qt6-qtpositioning+=	qt6/metatypes/qt6positioning*_metatypes.json
BUILDLINK_FILES.qt6-qtpositioning+=	qt6/qml/QtPositioning/*

.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# QT6_QTPOSITIONING_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qtpositioning
