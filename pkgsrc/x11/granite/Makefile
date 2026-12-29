# elementary Granite library: widgets and utilities for Pantheon apps.
# Pantheon shared GTK4 widget library.
DISTNAME=	granite-7.8.1
CATEGORIES=	x11
MASTER_SITES=	${MASTER_SITE_GITHUB:=elementary/}
GITHUB_TAG=	${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/elementary/granite
COMMENT=	Elementary library of GTK4 widgets and utilities
LICENSE=	gnu-lgpl-v3

USE_TOOLS+=	pkg-config msgfmt

TOOL_DEPENDS+=	sassc-[0-9]*:../../www/sassc
TOOLS_CREATE+=	sassc
TOOLS_PATH.sassc=	${TOOLBASE}/bin/sassc

.include "../../lang/vala/meson.mk"
MESON_ARGS+=	-Dintrospection=false
MESON_ARGS+=	-Ddemo=false

.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/gobject-introspection/buildlink3.mk"
.include "../../devel/libgee/buildlink3.mk"
.include "../../devel/meson/build.mk"
.include "../../x11/gtk4/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
