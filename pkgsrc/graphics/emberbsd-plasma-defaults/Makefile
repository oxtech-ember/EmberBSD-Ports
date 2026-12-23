# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Select the EmberBSD wallpaper in Plasma.
DISTNAME=	emberbsd-plasma-defaults-1.0
CATEGORIES=	graphics
MASTER_SITES=
DISTFILES=

MAINTAINER=	oxtech-ember@users.noreply.github.com
HOMEPAGE=	https://github.com/oxtech-ember/EmberBSD-Ports
COMMENT=	EmberBSD defaults for a Plasma desktop
LICENSE=	2-clause-bsd AND gnu-gpl-v2

NO_CONFIGURE=	yes
NO_BUILD=	yes
USE_LANGUAGES=	# none

# files/defaults: lookandfeel/org.kde.breeze/contents/defaults of KDE
# plasma-workspace 6.8.4 (GPL-2.0-or-later). Only the wallpaper differs.
DEPENDS+=	emberbsd-artwork>=1.0:../../graphics/emberbsd-artwork

THEME=		share/plasma/look-and-feel/org.emberbsd.desktop
INSTALLATION_DIRS=	${THEME}/contents share/examples/emberbsd-plasma-defaults
CONF_FILES=		${PREFIX}/share/examples/emberbsd-plasma-defaults/kdeglobals \
			${PKG_SYSCONFDIR}/xdg/kdeglobals
MAKE_DIRS=		${PKG_SYSCONFDIR}/xdg

.include "../../mk/bsd.prefs.mk"

do-install:
	${INSTALL_DATA} ${FILESDIR}/metadata.json ${DESTDIR}${PREFIX}/${THEME}/
	${INSTALL_DATA} ${FILESDIR}/defaults ${DESTDIR}${PREFIX}/${THEME}/contents/
	${INSTALL_DATA} ${FILESDIR}/kdeglobals \
	    ${DESTDIR}${PREFIX}/share/examples/emberbsd-plasma-defaults/

.include "../../mk/bsd.pkg.mk"
