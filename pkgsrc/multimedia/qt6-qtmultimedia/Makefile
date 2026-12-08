# $NetBSD: Makefile,v 1.46 2026/09/02 19:03:49 wiz Exp $

DISTNAME=	qtmultimedia-everywhere-src-${QTVERSION}
PKGNAME=	qt6-qtmultimedia-${QTVERSION}
PKGREVISION=	3
COMMENT=	Qt6 module with multimedia
CATEGORIES=	multimedia
LICENSE=	gnu-lgpl-v3 OR gnu-gpl-v2 OR gnu-gpl-v3

# ALSA is experimental
CONFIGURE_ARGS+=	-no-alsa

.include "options.mk"

.include "../../x11/qt6-qtbase/Makefile.common"

PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6Multimedia.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6MultimediaWidgets.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6SpatialAudio.pc

.if ${OPSYS} == "Darwin"
BUILDLINK_API_DEPENDS.qt6-qtshadertools+= qt6-qtshadertools>=6.12.1nb4
.endif
# These private headers are installed only when Qt enables their features.
.for _feature_ _header_ in egl qeglimagefunctions opengl qmultimedia_gl_support \
    vaapi qmultimedia_va_support vulkan qmultimedia_vulkan_support
GENERATE_PLIST+=	if ${GREP} -qx 'QT_FEATURE_${_feature_}:INTERNAL=ON' \
			    ${WRKSRC}/CMakeCache.txt; then \
			    ${ECHO} qt6/include/QtMultimedia/${PKGVERSION_NOREV}/QtMultimedia/private/${_header_}_p.h; \
			fi;
.endfor

.include "../../graphics/qt6-qtshadertools/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.if ${OPSYS} == "NetBSD" && (${MACHINE_ARCH} == "aarch64" || ${MACHINE_ARCH} == "x86_64") && !empty(PKG_OPTIONS:Mgstreamer)
.  if ${MACHINE_ARCH} == "aarch64"
PKGREVISION=	5
.  else
PKGREVISION=	4
.  endif
.endif

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	5	# Reissue: the earlier amd64 name is in a released record.
.endif
.include "../../mk/bsd.pkg.mk"
