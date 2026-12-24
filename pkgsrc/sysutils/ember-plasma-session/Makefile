# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Package the canonical ordinary-user service.
DISTNAME=	ember-plasma-session-1.0
PKGREVISION=	6
CATEGORIES=	sysutils
MASTER_SITES=
DISTFILES=

MAINTAINER=	oxtech-ember@users.noreply.github.com
HOMEPAGE=	https://github.com/oxtech-ember/EmberBSD-Ports
COMMENT=	Opt-in persistent ordinary-user Plasma session
LICENSE=	2-clause-bsd

NO_CONFIGURE=	yes
NO_BUILD=	yes
USE_LANGUAGES=	# none
ONLY_FOR_PLATFORM=	NetBSD-*-*

DEPENDS+=	plasma6-plasma-desktop>=6.8.2:../../x11/plasma6-plasma-desktop
DEPENDS+=	plasma6-plasma-workspace>=6.8.2nb3:../../x11/plasma6-plasma-workspace
DEPENDS+=	plasma6-kwin>=6.8.2nb2:../../x11/plasma6-kwin
# Display settings and the Meta+P screen layout chooser.
DEPENDS+=	plasma6-kscreen>=6.8.4:../../x11/plasma6-kscreen
# The EmberBSD wallpaper on each screen.
DEPENDS+=	emberbsd-plasma-defaults>=1.0:../../graphics/emberbsd-plasma-defaults
DEPENDS+=	qt6-qtbase>=6.12.1nb3:../../x11/qt6-qtbase
DEPENDS+=	perl>=5.44.0:../../lang/perl5
DEPENDS+=	dbus>=1.16.2:../../sysutils/dbus
DEPENDS+=	consolekit>=2.0.0nb8:../../sysutils/consolekit
DEPENDS+=	xwayland>=24.1.14nb3:../../wayland/xwayland

RCD_SCRIPTS=	ember_plasma
RCD_SCRIPT_SRC.ember_plasma=	${FILESDIR}/ember_plasma.rc
INSTALLATION_DIRS=	libexec share/examples/ember-plasma-session
CONF_FILES=		${PREFIX}/share/examples/ember-plasma-session/kded5rc \
			${PKG_SYSCONFDIR}/xdg/kded5rc
CONF_FILES+=		${PREFIX}/share/examples/ember-plasma-session/kwinrc \
			${PKG_SYSCONFDIR}/xdg/kwinrc
MAKE_DIRS=		${PKG_SYSCONFDIR}/xdg

.include "../../mk/bsd.prefs.mk"
.if ${PREFIX:U/usr/pkg} != "/usr/pkg"
PKG_FAIL_REASON+= "The canonical Plasma service requires PREFIX=/usr/pkg"
.endif

do-install:
	${INSTALL_SCRIPT} ${FILESDIR}/plasma-service.pl ${DESTDIR}${PREFIX}/libexec/ember-plasma-service
	${INSTALL_DATA} ${FILESDIR}/kded5rc ${DESTDIR}${PREFIX}/share/examples/ember-plasma-session/kded5rc
	${INSTALL_DATA} ${FILESDIR}/kwinrc ${DESTDIR}${PREFIX}/share/examples/ember-plasma-session/kwinrc

.include "../../mk/bsd.pkg.mk"
