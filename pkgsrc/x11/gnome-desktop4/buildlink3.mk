# $NetBSD$

BUILDLINK_TREE+=	gnome-desktop4

.if !defined(GNOME_DESKTOP4_BUILDLINK3_MK)
GNOME_DESKTOP4_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.gnome-desktop4+=	gnome-desktop4>=51.0
BUILDLINK_ABI_DEPENDS.gnome-desktop4?=	gnome-desktop4>=51.0
BUILDLINK_PKGSRCDIR.gnome-desktop4?=	../../x11/gnome-desktop4

.include "../../graphics/gdk-pixbuf2/buildlink3.mk"

.include "../../sysutils/gsettings-desktop-schemas/buildlink3.mk"
.include "../../textproc/iso-codes/buildlink3.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../x11/gtk4/buildlink3.mk"
.include "../../x11/xkeyboard-config/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-gnome-desktop4
