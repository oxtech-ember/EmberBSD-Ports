# $NetBSD$

.include "Makefile.common"

COMMENT=	Pantheon window and compositing manager on libmutter
DEPENDS+=	gala-schemas-${PKGVERSION_NOREV}{,nb*}:../../x11/gala-schemas

USE_TOOLS+=	pkg-config msgfmt
MESON_ARGS+=	-Dsystemd=false

# The schema also serves clients that do not run the compositor.
post-install:
	${RM} ${DESTDIR}${PREFIX}/share/glib-2.0/schemas/org.pantheon.desktop.gala.gschema.xml

.include "../../lang/vala/meson.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.if defined(EMBERBSD_WAYLAND_SCANNER)
.include "../../devel/wayland-protocols/cross-scanner.mk"
.else
PKG_FAIL_REASON+= "Cross gala requires the validated native Wayland scanner"
.endif
.endif

.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/glib2/schemas.mk"
.include "../../devel/gobject-introspection/buildlink3.mk"
.include "../../devel/libgee/buildlink3.mk"
.include "../../devel/meson/build.mk"
.include "../../devel/wayland/buildlink3.mk"
.include "../../devel/wayland-protocols/buildlink3.mk"
.include "../../inputmethod/ibus/buildlink3.mk"
.include "../../x11/granite/buildlink3.mk"
.include "../../x11/gnome-desktop4/buildlink3.mk"
.include "../../x11/gtk4/buildlink3.mk"
.include "../../wm/mutter/buildlink3.mk"
.include "../../devel/at-spi2-core/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../graphics/lcms2/buildlink3.mk"
.include "../../x11/libdisplay-info/buildlink3.mk"
.include "../../x11/libXcomposite/buildlink3.mk"
.include "../../x11/libXdamage/buildlink3.mk"
.include "../../x11/libXrandr/buildlink3.mk"
.include "../../x11/libXinerama/buildlink3.mk"
.include "../../x11/libXcursor/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../x11/libXfixes/buildlink3.mk"
.include "../../x11/libXi/buildlink3.mk"
.include "../../x11/libxkbcommon/buildlink3.mk"
.include "../../x11/libdrm/buildlink3.mk"
.include "../../x11/pixman/buildlink3.mk"
.include "../../x11/libei/buildlink3.mk"
.include "../../graphics/glycin/buildlink3.mk"
.include "../../devel/pango/buildlink3.mk"
.include "../../fonts/harfbuzz/buildlink3.mk"
.include "../../devel/libopeninput/buildlink3.mk"
.include "../../graphics/cairo/buildlink3.mk"
.include "../../graphics/colord/buildlink3.mk"
.include "../../graphics/gdk-pixbuf2/buildlink3.mk"
.include "../../graphics/graphene/buildlink3.mk"
.include "../../sysutils/gsettings-desktop-schemas/buildlink3.mk"
.include "../../textproc/json-glib/buildlink3.mk"
.include "../../x11/libxcb/buildlink3.mk"
.include "../../x11/xkeyboard-config/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
