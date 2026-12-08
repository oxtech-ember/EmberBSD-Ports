# $NetBSD: buildlink3.mk,v 1.21 2026/09/02 19:02:54 wiz Exp $

BUILDLINK_TREE+=	qt6-qtsvg

.if !defined(QT6_QTSVG_BUILDLINK3_MK)
QT6_QTSVG_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qtsvg+=	qt6-qtsvg>=6.12.1
BUILDLINK_ABI_DEPENDS.qt6-qtsvg+=	qt6-qtsvg>=6.12.1
BUILDLINK_PKGSRCDIR.qt6-qtsvg?=		../../graphics/qt6-qtsvg

BUILDLINK_INCDIRS.qt6-qtsvg+=	qt6/include
BUILDLINK_LIBDIRS.qt6-qtsvg+=	qt6/lib
BUILDLINK_LIBDIRS.qt6-qtsvg+=	qt6/plugins

# CMake's Qt6::Svg and Qt6::SvgWidgets refer to these module files.
BUILDLINK_CONTENTS_FILTER.qt6-qtsvg= \
	${EGREP} '(include.*/|\.h$$|\.idl$$|\.pc$$|/lib[^/]*\.[^/]*$$|lib/cmake/|share/cmake/|^qt6/metatypes/)'

.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# QT6_QTSVG_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qtsvg
