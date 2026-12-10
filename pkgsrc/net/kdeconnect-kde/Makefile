# $NetBSD$

.include "../../meta-pkgs/kde/applications-version.mk"

DISTNAME=	kdeconnect-kde-${KAPPSVER}
CATEGORIES=	net
MASTER_SITES=	https://download.kde.org/stable/release-service/${KAPPSVER}/src/
EXTRACT_SUFX=	.tar.xz

HOMEPAGE=	https://kdeconnect.kde.org/
COMMENT=	KDE Connect client libraries and interface
LICENSE=	gnu-gpl-v2 AND gnu-gpl-v3

.include "../../devel/cmake/build.mk"

PREFER.openssl=	pkgsrc

USE_LANGUAGES=	c c++
USE_CXX_FEATURES+=	c++20
USE_TOOLS+=	msgmerge pkg-config

DEPENDS+=	qt6-qtdeclarative>=6.12.1:../../lang/qt6-qtdeclarative

# PulseAudio plugins are not built. Qt Bluetooth is not in this sysroot,
# so the Bluetooth backend is not built. The daemon autostart and D-Bus
# activation file are moved aside so installing the package does not
# start pairing or open a listener.
CMAKE_CONFIGURE_ARGS+=	-DOPENSSL_ROOT_DIR:PATH=${BUILDLINK_DIR}
CMAKE_CONFIGURE_ARGS+=	-DWITH_PULSEAUDIO:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBLUETOOTH_ENABLED:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DINSTALL_UFW_APPLICATION_RULE:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTING:BOOL=OFF
CMAKE_CONFIGURE_ARGS+=	-DKDE_INSTALL_QMLDIR=qt6/qml
CMAKE_CONFIGURE_ARGS+=	-DKDE_INSTALL_QTPLUGINDIR=qt6/plugins

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
CMAKE_CONFIGURE_ARGS+=	-DWayland_Client_LIBRARY=${CROSS_DESTDIR}/usr/pkg/lib/libwayland-client.so
CMAKE_CONFIGURE_ARGS+=	-DWayland_Client_INCLUDE_DIR=${CROSS_DESTDIR}/usr/pkg/include
CMAKE_CONFIGURE_ARGS+=	-DWayland_Cursor_LIBRARY=${CROSS_DESTDIR}/usr/pkg/lib/libwayland-cursor.so
CMAKE_CONFIGURE_ARGS+=	-DWayland_Cursor_INCLUDE_DIR=${CROSS_DESTDIR}/usr/pkg/include
CMAKE_CONFIGURE_ARGS+=	-DWaylandProtocols_DATADIR=${CROSS_DESTDIR}/usr/pkg/share/wayland-protocols
.endif

post-install:
	# Some hosts also install the plugins below lib/plugins and the declarative
	# plugin below lib/qml. Qt loads them only below qt6/plugins and qt6/qml.
	# Remove these copies, so that the package is the same on all hosts.
	${RM} -rf ${DESTDIR:Q}${PREFIX:Q}/lib/plugins/kdeconnect \
	    ${DESTDIR:Q}${PREFIX:Q}/lib/plugins/kf6/kfileitemaction/kdeconnectfileitemaction.so \
	    ${DESTDIR:Q}${PREFIX:Q}/lib/plugins/kf6/kio/*kdeconnect.so \
	    ${DESTDIR:Q}${PREFIX:Q}/lib/qml/org/kde/kdeconnect
	for d in lib/plugins/kf6/kfileitemaction lib/plugins/kf6/kio lib/plugins/kf6 \
	    lib/plugins lib/qml/org/kde lib/qml/org lib/qml; do \
		rmdir ${DESTDIR:Q}${PREFIX:Q}/$$d 2>/dev/null || ${TRUE}; \
	done
	rmdir ${DESTDIR:Q}${PREFIX:Q}/etc 2>/dev/null || ${TRUE}
	${MKDIR} ${DESTDIR}${PREFIX}/share/examples/kdeconnect-kde
	for f in \
		${DESTDIR}${PREFIX}/share/autostart/org.kde.kdeconnect.daemon.desktop \
		${DESTDIR}${PREFIX}/etc/xdg/autostart/org.kde.kdeconnect.daemon.desktop \
		${DESTDIR}${PREFIX}/share/dbus-1/services/org.kde.kdeconnect.service; do \
		if [ -f "$$f" ]; then \
			${MV} "$$f" ${DESTDIR}${PREFIX}/share/examples/kdeconnect-kde/; \
		fi; \
	done

.include "../../x11/kf6-qqc2-desktop-style/buildlink3.mk"

# The mousepad plugin includes linux/input.h; input-headers provides it.
BUILDLINK_DEPMETHOD.input-headers=	build
.include "../../devel/input-headers/buildlink3.mk"
.include "../../x11/libei/buildlink3.mk"

.include "../../devel/kf6-kcolorscheme/buildlink3.mk"
.include "../../devel/kf6-kcoreaddons/buildlink3.mk"
.include "../../devel/kf6-kcrash/buildlink3.mk"
.include "../../sysutils/kf6-kdbusaddons/buildlink3.mk"
.include "../../devel/kf6-ki18n/buildlink3.mk"
.include "../../devel/kf6-kio/buildlink3.mk"
.include "../../devel/kf6-kitemmodels/buildlink3.mk"
.include "../../devel/kf6-knotifications/buildlink3.mk"
.include "../../devel/kf6-kpackage/buildlink3.mk"
.include "../../devel/kf6-kpeople/buildlink3.mk"
.include "../../devel/kf6-kservice/buildlink3.mk"
.include "../../devel/extra-cmake-modules/buildlink3.mk"
.include "../../devel/wayland-protocols/buildlink3.mk"
.include "../../devel/wayland/buildlink3.mk"
.include "../../graphics/kf6-kiconthemes/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../misc/kf6-kstatusnotifieritem/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.if ${OPSYS} != "Darwin"
.include "../../sysutils/dbus/buildlink3.mk"
.endif
.include "../../sysutils/kf6-solid/buildlink3.mk"
.include "../../x11/kf6-kguiaddons/buildlink3.mk"
.include "../../x11/kf6-kirigami/buildlink3.mk"
.include "../../x11/kf6-kwindowsystem/buildlink3.mk"
.include "../../x11/kirigami-addons/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libXtst/buildlink3.mk"
.include "../../x11/libfakekey/buildlink3.mk"
.include "../../x11/libxkbcommon/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../devel/qt6-qtwayland/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
