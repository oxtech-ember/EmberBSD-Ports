# $NetBSD$

DISTNAME=	gnome-desktop-51.0
PKGNAME=	${DISTNAME:S/gnome-desktop-/gnome-desktop4-/}
PKGREVISION=	1
CATEGORIES=	x11 gnome
MASTER_SITES=	https://download.gnome.org/sources/gnome-desktop/51/
EXTRACT_SUFX=	.tar.xz

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.gnome.org/
COMMENT=	GTK4 GNOME desktop support library
LICENSE=	gnu-gpl-v2 AND gnu-lgpl-v2

TOOL_DEPENDS+=	gdbus-codegen-[0-9]*:../../devel/gdbus-codegen

USE_TOOLS+=	itstool msgfmt pkg-config
PKGCONFIG_OVERRIDE+=	output/meson-private/gnome-desktop-4.pc
PKGCONFIG_OVERRIDE+=	output/meson-private/gnome-bg-4.pc
PKGCONFIG_OVERRIDE_STAGE=	post-build

MESON_ARGS+=	-Dbuild_gtk4=true -Dintrospection=false
MESON_ARGS+=	-Dlegacy_library=false
MESON_ARGS+=	-Dsystemd=disabled -Dudev=disabled
MESON_ARGS+=	-Ddesktop_docs=false -Ddebug_tools=false -Dgtk_doc=false
MESON_ARGS+=	-Dinstalled_tests=false -Dqr=disabled

.include "../../devel/meson/build.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../graphics/gdk-pixbuf2/buildlink3.mk"
.include "../../sysutils/gsettings-desktop-schemas/buildlink3.mk"
.include "../../textproc/iso-codes/buildlink3.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../x11/gtk4/buildlink3.mk"
.include "../../x11/xkeyboard-config/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
