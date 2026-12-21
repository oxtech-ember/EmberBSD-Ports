# $NetBSD: buildlink3.mk,v 1.6 2026/09/02 19:05:01 wiz Exp $

BUILDLINK_TREE+=	qt6-qtwebengine

.if !defined(QT6_QTWEBENGINE_BUILDLINK3_MK)
QT6_QTWEBENGINE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qtwebengine+=	qt6-qtwebengine>=6.8.2
BUILDLINK_ABI_DEPENDS.qt6-qtwebengine+=	qt6-qtwebengine>=6.140.1
BUILDLINK_PKGSRCDIR.qt6-qtwebengine?=	../../www/qt6-qtwebengine

# CMake's Qt6 targets of this module refer to its metatypes files.
BUILDLINK_CONTENTS_FILTER.qt6-qtwebengine= \
	${EGREP} '(include.*/|\.h$$|\.idl$$|\.pc$$|/lib[^/]*\.[^/]*$$|lib/cmake/|share/cmake/|^qt6/metatypes/)'

.include "../../geography/qt6-qtpositioning/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../www/qt6-qtwebchannel/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# QT6_QTWEBENGINE_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qtwebengine
