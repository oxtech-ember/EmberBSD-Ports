# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted), native KCMUtils desktop file generator.
.if !defined(EMBERBSD_KF6_KCMUTILS_CROSS_MK)
EMBERBSD_KF6_KCMUTILS_CROSS_MK=	yes
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../meta-pkgs/kde/kf6-version.mk"
# KF6::kcmdesktopfilegenerator runs on the build host. It comes from
# devel/kf6-kcmutils-tools, a native package of the same release, and
# KF6KCMUtilsConfig.cmake imports it from KF6_HOST_TOOLING.
# On a host with the target ABI (EmberBSD amd64 for amd64), the full package
# installs the same tool at the same path, and a desktop on that host needs
# the full package; the split tool package conflicts with it.
.if ${EMBERBSD_CROSS_HOST_IS_TARGET:Uno} == "yes"
TOOL_DEPENDS+=	kf6-kcmutils-${KF6VER}{,nb[0-9]*}:../../devel/kf6-kcmutils
.else
TOOL_DEPENDS+=	kf6-kcmutils-tools-${KF6VER}{,nb[0-9]*}:../../devel/kf6-kcmutils-tools
.endif
.include "../../meta-pkgs/kde/host-tooling.mk"
.endif
.endif
