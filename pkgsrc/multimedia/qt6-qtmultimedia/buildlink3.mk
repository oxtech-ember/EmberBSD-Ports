# $NetBSD: buildlink3.mk,v 1.27 2026/09/02 19:03:49 wiz Exp $

BUILDLINK_TREE+=	qt6-qtmultimedia

.if !defined(QT6_QTMULTIMEDIA_BUILDLINK3_MK)
QT6_QTMULTIMEDIA_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qt6-qtmultimedia+=	qt6-qtmultimedia>=6.12.1
BUILDLINK_ABI_DEPENDS.qt6-qtmultimedia+=	qt6-qtmultimedia>=6.12.1
BUILDLINK_PKGSRCDIR.qt6-qtmultimedia?=		../../multimedia/qt6-qtmultimedia

# The Qt Multimedia CMake targets refer to the installed metatype files.
BUILDLINK_CONTENTS_FILTER.qt6-qtmultimedia= \
	${EGREP} '(include.*/|\.h$$|\.idl$$|\.pc$$|/lib[^/]*\.[^/]*$$|lib/cmake/|share/cmake/|^qt6/metatypes/)'

pkgbase := qt6-qtmultimedia
.include "../../mk/pkg-build-options.mk"

.if ${PKG_BUILD_OPTIONS.qt6-qtmultimedia:Mgstreamer}
.include "../../multimedia/gst-plugins1-base/buildlink3.mk"
.endif
.if ${PKG_BUILD_OPTIONS.qt6-qtmultimedia:Mpulseaudio}
.include "../../audio/pulseaudio/buildlink3.mk"
.endif
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# QT6_QTMULTIMEDIA_BUILDLINK3_MK

BUILDLINK_TREE+=	-qt6-qtmultimedia
