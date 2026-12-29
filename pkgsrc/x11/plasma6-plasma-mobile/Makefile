# $NetBSD$

DISTNAME=	plasma-mobile-${PLASMAVER}
PKGREVISION=	5
CATEGORIES=	x11

HOMEPAGE=	https://plasma-mobile.org/
COMMENT=	Plasma shell additions for mobile form factors
LICENSE=	gnu-gpl-v3 AND gnu-lgpl-v2.1 AND mit

.include "../../meta-pkgs/kde/plasma6.mk"

USE_CXX_FEATURES+=	c++20
USE_TOOLS+=		msgmerge pkg-config

# The recording quick setting is dropped with KPipeWire; see the patches.
SUBST_CLASSES+=		qmlpipewire
SUBST_STAGE.qmlpipewire=	post-patch
SUBST_FILES.qmlpipewire=	shell/contents/configuration/AboutPlugins.qml
SUBST_NOOP_OK.qmlpipewire=	yes

# The shell links libKF6Package directly. The cross build also needs the
# host kpackagetool, which the buildlink records only as a tool dependency.
DEPENDS+=	kf6-kpackage>=6.31.0:../../devel/kf6-kpackage

# Use Qt output order on Wayland compositors without the KDE protocol.
BUILDLINK_API_DEPENDS.plasma6-plasma-workspace+=	plasma6-plasma-workspace>=${PLASMAVER}nb1

# QML imports loaded by the shell at runtime.
# startplasmamobile sets QT_QUICK_CONTROLS_STYLE=org.kde.breeze.
DEPENDS+=	plasma6-qqc2-breeze-style>=${PLASMAVER}:../../graphics/plasma6-qqc2-breeze-style
DEPENDS+=	plasma6-plasma-nano>=${PLASMAVER}:../../x11/plasma6-plasma-nano
DEPENDS+=	plasma6-powerdevil>=${PLASMAVER}:../../sysutils/plasma6-powerdevil
DEPENDS+=	plasma6-plasma-pa>=${PLASMAVER}:../../audio/plasma6-plasma-pa
# BluetoothInfo is a QML singleton created even with no Bluetooth adapter.
DEPENDS+=	kf6-bluez-qt-[0-9]*:../../net/kf6-bluez-qt
DEPENDS+=	ember-wifi>=0.1.0:../../net/ember-wifi

# Plasma installs these QML directories verbatim.
post-patch:
	${RM} -f ${WRKSRC}/quicksettings/wifi/contents/ui/main.qml.orig

.include "../../devel/kf6-kpackage/buildlink3.mk"
.include "../../security/kf6-kauth/buildlink3.mk"
.include "../../devel/kf6-kitemmodels/buildlink3.mk"
.include "../../devel/kf6-knotifications/buildlink3.mk"
.include "../../devel/libudev-bsd/buildlink3.mk"
.include "../../devel/plasma-wayland-protocols/buildlink3.mk"
.include "../../devel/qcoro/buildlink3.mk"
.include "../../devel/qt6-qtwayland/buildlink3.mk"
.include "../../x11/kirigami-addons/buildlink3.mk"
.include "../../graphics/libepoxy/buildlink3.mk"
.include "../../x11/kf6-kconfigwidgets/buildlink3.mk"
.include "../../devel/kf6-kcoreaddons/buildlink3.mk"
.include "../../devel/kf6-ki18n/buildlink3.mk"
.include "../../devel/kf6-kio/buildlink3.mk"
.include "../../x11/kf6-kirigami/buildlink3.mk"
.include "../../graphics/kf6-ksvg/buildlink3.mk"
.include "../../x11/kf6-kwindowsystem/buildlink3.mk"
.include "../../x11/kf6-kxmlgui/buildlink3.mk"
.include "../../x11/libxkbcommon/buildlink3.mk"
.include "../../devel/plasma6-kwayland/buildlink3.mk"
.include "../../x11/plasma6-kwin/buildlink3.mk"
.include "../../x11/plasma6-layer-shell-qt/buildlink3.mk"
.include "../../x11/plasma6-libkscreen/buildlink3.mk"
.include "../../x11/plasma6-libplasma/buildlink3.mk"
.include "../../x11/plasma6-plasma-activities/buildlink3.mk"
.include "../../x11/plasma6-plasma-workspace/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../x11/xcb-util/buildlink3.mk"
.include "../../x11/xcb-util-cursor/buildlink3.mk"
.include "../../x11/xcb-util-keysyms/buildlink3.mk"
.include "../../x11/xcb-util-wm/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
