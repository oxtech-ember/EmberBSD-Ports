# $NetBSD: buildlink3.mk,v 1.20 2026/09/02 19:03:08 wiz Exp $

BUILDLINK_TREE+=	qt6-qtvirtualkeyboard

.if !defined(QT6_QTVIRTUALKEYBOARD_BUILDLINK3_MK)
QT6_QTVIRTUALKEYBOARD_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qtvirtualkeyboard+=	qt6-qtvirtualkeyboard>=6.12.1
BUILDLINK_ABI_DEPENDS.qt6-qtvirtualkeyboard+=	qt6-qtvirtualkeyboard>=6.12.1
BUILDLINK_PKGSRCDIR.qt6-qtvirtualkeyboard?=	../../inputmethod/qt6-qtvirtualkeyboard
BUILDLINK_INCDIRS.qt6-qtvirtualkeyboard+=	qt6/include
BUILDLINK_LIBDIRS.qt6-qtvirtualkeyboard+=	qt6/lib qt6/plugins
# Consumers read the CMake files and the QML and metatypes data of Qt.
BUILDLINK_CONTENTS_FILTER.qt6-qtvirtualkeyboard= \
	${EGREP} '(include.*/|\.h$$|\.pc$$|/lib[^/]*\.[^/]*$$|lib/cmake/|^qt6/(qml|metatypes)/)'

.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# QT6_QTVIRTUALKEYBOARD_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qtvirtualkeyboard
