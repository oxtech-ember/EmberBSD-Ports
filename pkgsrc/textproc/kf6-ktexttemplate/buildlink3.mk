# $NetBSD: buildlink3.mk,v 1.11 2026/09/02 19:04:43 wiz Exp $

BUILDLINK_TREE+=	kf6-ktexttemplate

.if !defined(KF6_KTEXTTEMPLATE_BUILDLINK3_MK)
KF6_KTEXTTEMPLATE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.kf6-ktexttemplate+=	kf6-ktexttemplate>=6.31.0
BUILDLINK_ABI_DEPENDS.kf6-ktexttemplate+=	kf6-ktexttemplate>=6.31.0
BUILDLINK_PKGSRCDIR.kf6-ktexttemplate?=		../../textproc/kf6-ktexttemplate
# KF6TextTemplateTargets.cmake checks that its plugin files exist.
BUILDLINK_FILES.kf6-ktexttemplate+=	qt6/plugins/kf6/ktexttemplate/*.so

.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.endif	# KF6_KTEXTTEMPLATE_BUILDLINK3_MK

BUILDLINK_TREE+=	-kf6-ktexttemplate
