# $NetBSD: Makefile,v 1.31 2026/09/02 19:02:54 wiz Exp $

DISTNAME=	qtshadertools-everywhere-src-${QTVERSION}
PKGNAME=	qt6-qtshadertools-${QTVERSION}
PKGREVISION=	3
COMMENT=	Qt6 shadertools
CATEGORIES=	graphics
LICENSE=	gnu-gpl-v3

.include "../../x11/qt6-qtbase/Makefile.common"

PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6ShaderTools.pc

.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/full-tools-required.mk"
.include "host-tools.mk"
.include "../../graphics/glslang/buildlink3.mk"
.include "../../graphics/spirv-cross/buildlink3.mk"
# Shader remapping links the SPIRV-Tools static library.
BUILDLINK_ABI_DEPENDS.spirv-tools+=	spirv-tools>=2026.5
.include "../../parallel/spirv-tools/buildlink3.mk"
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && \
    (${MACHINE_ARCH} == "aarch64" || ${MACHINE_ARCH} == "x86_64")
PKGREVISION=	4	# Record the new SPIRV-Tools static code.
.endif

.include "../../mk/bsd.pkg.mk"
