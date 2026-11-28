# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted), native KAuth policy generator.
.if !defined(EMBERBSD_KF6_KAUTH_CROSS_MK)
EMBERBSD_KF6_KAUTH_CROSS_MK=	yes
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../meta-pkgs/kde/kf6-version.mk"
# KF6::kauth-policy-gen runs on the build host. It comes from
# security/kf6-kauth-policy-gen, a native package of the same release, and
# KF6AuthConfig.cmake imports it from KF6_HOST_TOOLING.
# On a host with the target ABI (EmberBSD amd64 for amd64), the full package
# installs the same tool at the same path, and a desktop on that host needs
# the full package; the split tool package conflicts with it.
.if ${EMBERBSD_CROSS_HOST_IS_TARGET:Uno} == "yes"
TOOL_DEPENDS+=	kf6-kauth-${KF6VER}{,nb[0-9]*}:../../security/kf6-kauth
.else
TOOL_DEPENDS+=	kf6-kauth-policy-gen-${KF6VER}{,nb[0-9]*}:../../security/kf6-kauth-policy-gen
.endif
.include "../../meta-pkgs/kde/host-tooling.mk"
.endif
.endif
