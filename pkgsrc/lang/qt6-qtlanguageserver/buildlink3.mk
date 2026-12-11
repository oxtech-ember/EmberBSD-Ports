# $NetBSD: buildlink3.mk,v 1.21 2026/09/02 19:03:13 wiz Exp $

BUILDLINK_TREE+=	qt6-qtlanguageserver

.if !defined(QT6_QTLANGUAGESERVER_BUILDLINK3_MK)
QT6_QTLANGUAGESERVER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qtlanguageserver+=	qt6-qtlanguageserver>=6.12.1
BUILDLINK_ABI_DEPENDS.qt6-qtlanguageserver+=	qt6-qtlanguageserver>=6.12.1
BUILDLINK_PKGSRCDIR.qt6-qtlanguageserver?=	../../lang/qt6-qtlanguageserver

# The Qt CMake targets of this package refer to its installed metatype files.
BUILDLINK_CONTENTS_FILTER.qt6-qtlanguageserver= \
	${EGREP} '(include.*/|\.h$$|\.idl$$|\.pc$$|/lib[^/]*\.[^/]*$$|lib/cmake/|share/cmake/|^qt6/metatypes/)'

.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# QT6_QTLANGUAGESERVER_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qtlanguageserver
