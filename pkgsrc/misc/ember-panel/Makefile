# EmberBSD: full-screen Qt 6 MQTT panel for clock, weather and home status.
DISTNAME= EmberBSD-Examples
PKGNAME= ember-panel-0.1.0
CATEGORIES= misc
MASTER_SITES= ${MASTER_SITE_GITHUB:=oxtech-ember/}
GITHUB_PROJECT= EmberBSD-Examples
GITHUB_TAG=	acc1eecf9c4a69745fc6c4584ed9d8849ea3377c
WRKSRC= ${WRKDIR}/${GITHUB_PROJECT}-${GITHUB_TAG}/desktop/ember-panel

HOMEPAGE= https://github.com/oxtech-ember/EmberBSD-Examples/tree/${GITHUB_TAG}/desktop/ember-panel
COMMENT= Full-screen Qt 6 home status panel using MQTT
LICENSE= 2-clause-bsd

USE_LANGUAGES= c++
USE_CXX_FEATURES= c++17
CMAKE_CONFIGURE_ARGS+= -DCMAKE_SKIP_INSTALL_RPATH:BOOL=ON

MAKE_DIRS+= ${PKG_SYSCONFDIR}/xdg/autostart
CONF_FILES+= ${PREFIX}/share/examples/ember-panel/autostart/ember-panel-autostart.desktop \
	${PKG_SYSCONFDIR}/xdg/autostart/ember-panel.desktop

.include "../../net/mosquitto/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
