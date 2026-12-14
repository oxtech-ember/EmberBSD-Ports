# $NetBSD: buildlink3.mk,v 1.21 2026/09/02 19:05:01 wiz Exp $

BUILDLINK_TREE+=	qt6-qthttpserver

.if !defined(QT6_QTHTTPSERVER_BUILDLINK3_MK)
QT6_QTHTTPSERVER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qthttpserver+=	qt6-qthttpserver>=6.12.1
BUILDLINK_ABI_DEPENDS.qt6-qthttpserver+=	qt6-qthttpserver>=6.12.1
BUILDLINK_PKGSRCDIR.qt6-qthttpserver?=		../../www/qt6-qthttpserver
BUILDLINK_FILES.qt6-qthttpserver+=	qt6/metatypes/qt6httpserver_metatypes.json

.include "../../net/qt6-qtwebsockets/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# QT6_QTHTTPSERVER_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qthttpserver
