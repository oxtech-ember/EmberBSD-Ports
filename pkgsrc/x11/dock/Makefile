# $NetBSD$

DISTNAME=	dock-9.1.0
PKGREVISION=	2
CATEGORIES=	x11
MASTER_SITES=	${MASTER_SITE_GITHUB:=elementary/}
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/elementary/dock
COMMENT=	Elementary dock and applications launcher
LICENSE=	gnu-gpl-v3

DEPENDS+=	gala-schemas>=9.0.0:../../x11/gala-schemas

USE_TOOLS+=	pkg-config msgfmt
MESON_ARGS+=	-Dworkspace-switcher=true

.include "../../lang/vala/meson.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.if defined(EMBERBSD_WAYLAND_SCANNER)
.include "../../devel/wayland-protocols/cross-scanner.mk"
.else
PKG_FAIL_REASON+= "Cross dock requires the validated native Wayland scanner"
.endif
.endif

.include "../../converters/fribidi/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/glib2/schemas.mk"
.include "../../devel/libgee/buildlink3.mk"
.include "../../devel/meson/build.mk"
.include "../../fonts/harfbuzz/buildlink3.mk"
.include "../../graphics/cairo/buildlink3.mk"
.include "../../graphics/graphene/buildlink3.mk"
.include "../../textproc/libxmlb/buildlink3.mk"
.include "../../x11/gtk4/buildlink3.mk"
.include "../../x11/granite/buildlink3.mk"
.include "../../x11/gnome-desktop4/buildlink3.mk"
.include "../../devel/libadwaita/buildlink3.mk"
.include "../../devel/appstream/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../devel/wayland/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
