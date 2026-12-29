# $NetBSD$

DISTNAME=	plasma-bigscreen-${PLASMAVER}
PKGREVISION=	3
CATEGORIES=	x11

HOMEPAGE=	https://plasma-bigscreen.org/
COMMENT=	Plasma shell for large displays
LICENSE=	gnu-gpl-v2 AND gnu-lgpl-v2.1

.include "../../meta-pkgs/kde/plasma6.mk"

# Web apps require Qt WebEngine. The controller uses Linux EVIOCGUNIQ.
# The home screen opens ember-wifi, so the PlasmaNM KCM is unnecessary.

USE_TOOLS+=	msgmerge pkg-config

DEPENDS+=	qt6-qtdeclarative>=6.12.1:../../lang/qt6-qtdeclarative
DEPENDS+=	kf6-kpackage>=6.31.0:../../devel/kf6-kpackage

# Use Qt output order on Wayland compositors without the KDE protocol.
BUILDLINK_API_DEPENDS.plasma6-plasma-workspace+=	plasma6-plasma-workspace>=${PLASMAVER}nb1

# QML imports loaded by the shell at runtime.
DEPENDS+=	plasma6-plasma-nano>=${PLASMAVER}:../../x11/plasma6-plasma-nano
DEPENDS+=	plasma6-powerdevil>=${PLASMAVER}:../../sysutils/plasma6-powerdevil
DEPENDS+=	plasma6-plasma-pa>=${PLASMAVER}:../../audio/plasma6-plasma-pa
DEPENDS+=	ember-wifi>=0.1.0:../../net/ember-wifi

CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_WEBAPP_VIEWER:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_WIFI_KCM:BOOL=OFF

# Plasma installs these QML directories verbatim.
post-patch:
	${RM} -f ${WRKSRC}/containments/homescreen/package/contents/ui/homeoverlay/ColumnActionsRow.qml.orig
	${RM} -f ${WRKSRC}/containments/homescreen/package/contents/ui/indicators/Wifi.qml.orig

.include "../../devel/SDL3/buildlink3.mk"
.include "../../devel/kf6-kcmutils/buildlink3.mk"
.include "../../devel/kf6-kconfig/buildlink3.mk"
.include "../../devel/kf6-kcoreaddons/buildlink3.mk"
.include "../../devel/kf6-kcolorscheme/buildlink3.mk"
.include "../../devel/kf6-ki18n/buildlink3.mk"
.include "../../devel/kf6-kio/buildlink3.mk"
.include "../../devel/kf6-knotifications/buildlink3.mk"
.include "../../devel/plasma-wayland-protocols/buildlink3.mk"
.include "../../devel/qcoro/buildlink3.mk"
.include "../../devel/qt6-qtwayland/buildlink3.mk"
.include "../../devel/wayland/buildlink3.mk"
.include "../../graphics/kf6-kiconthemes/buildlink3.mk"
.include "../../graphics/kf6-ksvg/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../net/kdeconnect-kde/buildlink3.mk"
.include "../../net/kf6-bluez-qt/buildlink3.mk"
.include "../../sysutils/kf6-kdbusaddons/buildlink3.mk"
.include "../../x11/kf6-kglobalaccel/buildlink3.mk"
.include "../../x11/kf6-kirigami/buildlink3.mk"
.include "../../x11/kf6-kwindowsystem/buildlink3.mk"
.include "../../x11/plasma6-libkscreen/buildlink3.mk"
.include "../../x11/plasma6-libplasma/buildlink3.mk"
.include "../../x11/plasma6-plasma-activities-stats/buildlink3.mk"
.include "../../x11/plasma6-plasma-activities/buildlink3.mk"
.include "../../x11/plasma6-plasma-workspace/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
