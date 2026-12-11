# $NetBSD: buildlink3.mk,v 1.22 2026/09/02 19:02:54 wiz Exp $

BUILDLINK_TREE+=	qt6-qtshadertools

.if !defined(QT6_QTSHADERTOOLS_BUILDLINK3_MK)
QT6_QTSHADERTOOLS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qtshadertools+=	qt6-qtshadertools>=6.12.1
BUILDLINK_ABI_DEPENDS.qt6-qtshadertools+=	qt6-qtshadertools>=6.12.1
BUILDLINK_PKGSRCDIR.qt6-qtshadertools?=		../../graphics/qt6-qtshadertools

# The Qt CMake targets of this package refer to its installed metatype files.
BUILDLINK_CONTENTS_FILTER.qt6-qtshadertools= \
	${EGREP} '(include.*/|\.h$$|\.idl$$|\.pc$$|/lib[^/]*\.[^/]*$$|lib/cmake/|share/cmake/|^qt6/metatypes/)'

BUILDLINK_FILES.qt6-qtshadertools+=	bin/qsb

.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/full-tools-required.mk"
.include "host-tools.mk"
.endif	# QT6_QTSHADERTOOLS_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qtshadertools
