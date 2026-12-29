# $NetBSD$

DISTNAME=	mutter-50.7
CATEGORIES=	wm x11
MASTER_SITES=	https://download.gnome.org/sources/mutter/50/
EXTRACT_SUFX=	.tar.xz

HOMEPAGE=	https://gitlab.gnome.org/GNOME/mutter
COMMENT=	Compositor and window manager library (libmutter-18)
LICENSE=	gnu-gpl-v2

USE_TOOLS+=	pkg-config msgfmt
TOOL_DEPENDS+=	libxcvt>=0.1.1:../../x11/libxcvt
TOOL_DEPENDS+=	${PYPKGPREFIX}-docutils-[0-9]*:../../textproc/py-docutils

SUBST_CLASSES+=		rst2man
SUBST_STAGE.rst2man=	pre-configure
SUBST_FILES.rst2man=	doc/man/meson.build
SUBST_SED.rst2man=	-e "s,'rst2man','rst2man-${PYVERSSUFFIX}',g"

MESON_ARGS+=	-Dlogind=false -Dnative_backend=true -Dudev=true
MESON_ARGS+=	-Dxwayland=false -Dremote_desktop=false -Dlibwacom=false
MESON_ARGS+=	-Dsound_player=false -Ddocs=false -Dtests=disabled
MESON_ARGS+=	-Dstartup_notification=false -Dprofiler=false
MESON_ARGS+=	-Dintrospection=true -Ddevkit=disabled -Dbash_completion=false

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
MESON_BINARIES+=	cvt
MESON_BINARY.cvt=	${TOOLBASE}/bin/cvt
.if defined(EMBERBSD_WAYLAND_SCANNER)
.include "../../devel/wayland-protocols/cross-scanner.mk"
.else
PKG_FAIL_REASON+= "Cross mutter requires the validated native Wayland scanner"
.endif
.endif

.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/glib2/schemas.mk"
.include "../../devel/gobject-introspection/buildlink3.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
EMBERBSD_GI_MESON_OPTIONS=	no
.include "../../devel/gobject-introspection/cross.mk"
.endif
.include "../../devel/libgudev/buildlink3.mk"
.include "../../devel/libopeninput/buildlink3.mk"
.include "../../devel/meson/build.mk"
.include "../../devel/wayland/buildlink3.mk"
.include "../../devel/wayland-protocols/buildlink3.mk"
.include "../../textproc/json-glib/buildlink3.mk"
.include "../../sysutils/gsettings-desktop-schemas/buildlink3.mk"
.include "../../x11/gtk4/buildlink3.mk"
.include "../../x11/libXcomposite/buildlink3.mk"
.include "../../x11/libXcursor/buildlink3.mk"
.include "../../x11/libXdamage/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../x11/libXfixes/buildlink3.mk"
.include "../../x11/libXi/buildlink3.mk"
.include "../../x11/libXinerama/buildlink3.mk"
.include "../../x11/libXrandr/buildlink3.mk"
.include "../../x11/libxcb/buildlink3.mk"
.include "../../x11/libXau/buildlink3.mk"
.include "../../x11/xkeyboard-config/buildlink3.mk"
.include "../../x11/gnome-desktop4/buildlink3.mk"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../graphics/cairo/buildlink3.mk"
.include "../../graphics/graphene/buildlink3.mk"
.include "../../graphics/gdk-pixbuf2/buildlink3.mk"
.include "../../graphics/colord/buildlink3.mk"
.include "../../graphics/glycin/buildlink3.mk"
.include "../../x11/libxkbcommon/buildlink3.mk"
.include "../../devel/at-spi2-core/buildlink3.mk"
.include "../../graphics/lcms2/buildlink3.mk"
.include "../../x11/libei/buildlink3.mk"
.include "../../x11/libdrm/buildlink3.mk"
.include "../../x11/pixman/buildlink3.mk"
.include "../../x11/libdisplay-info/buildlink3.mk"
.include "../../devel/pango/buildlink3.mk"
.include "../../fonts/harfbuzz/buildlink3.mk"
.include "../../lang/python/tool.mk"
.include "../../mk/bsd.pkg.mk"
