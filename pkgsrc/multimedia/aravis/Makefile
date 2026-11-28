# $NetBSD$

DISTNAME=	aravis-0.8.36
PKGREVISION=	1
CATEGORIES=	multimedia
MASTER_SITES=	${MASTER_SITE_GITHUB:=AravisProject/}
GITHUB_RELEASE=	${PKGVERSION_NOREV}
EXTRACT_SUFX=	.tar.xz

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/AravisProject/aravis
COMMENT=	Library for GenICam GigE Vision and USB3 Vision cameras
LICENSE=	gnu-lgpl-v2.1

USE_TOOLS+=	pkg-config
USE_LANGUAGES=	c c++

# Library and command line tools only; the GTK viewer, the GStreamer
# plugin and introspection are separate consumers. Packet sockets are
# Linux-only.
MESON_ARGS+=	-Dviewer=disabled
MESON_ARGS+=	-Dgst-plugin=disabled
MESON_ARGS+=	-Dusb=enabled
MESON_ARGS+=	-Dpacket-socket=disabled
MESON_ARGS+=	-Dintrospection=disabled
MESON_ARGS+=	-Ddocumentation=disabled
MESON_ARGS+=	-Dtests=true

.include "../../mk/bsd.prefs.mk"

.if ${USE_CROSS_COMPILE:tl} == "yes"
# gnome.mkenums_simple() and gnome.compile_resources() run build host tools.
# The target pkg-config files name target programs inside the sysroot.
TOOL_DEPENDS+=		glib2>=0:../../devel/glib2
TOOL_DEPENDS+=		glib2-tools>=0:../../devel/glib2-tools
MESON_BINARIES+=	glib-mkenums glib-compile-resources
MESON_BINARY.glib-mkenums=		${TOOLBASE}/bin/glib-mkenums
MESON_BINARY.glib-compile-resources=	${TOOLBASE}/bin/glib-compile-resources
.endif

PKGCONFIG_OVERRIDE_STAGE=	pre-install
PKGCONFIG_OVERRIDE+=		output/meson-private/aravis-0.8.pc

.include "../../devel/meson/build.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/libusb1/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../textproc/libxml2/buildlink3.mk"
.include "../../mk/bsd.fast.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
PKGREVISION=	2	# Reissue the occupied AArch64 name.
.endif

.include "../../mk/bsd.pkg.mk"
