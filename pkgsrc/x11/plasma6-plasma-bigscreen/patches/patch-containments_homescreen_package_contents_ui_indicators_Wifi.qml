$NetBSD$

Open the native EmberBSD Wi-Fi manager on systems without PlasmaNM.

--- containments/homescreen/package/contents/ui/indicators/Wifi.qml.orig
+++ containments/homescreen/package/contents/ui/indicators/Wifi.qml
@@ -6,32 +6,15 @@
 */
 
 import QtQuick
-import QtQuick.Layouts
-import org.kde.plasma.core as PlasmaCore
-import org.kde.plasma.components as PlasmaComponents
-import org.kde.plasma.networkmanagement as PlasmaNM
-import org.kde.kirigami as Kirigami
-import org.kde.plasma.private.nanoshell as NanoShell
 import org.kde.plasma.plasmoid
 
 AbstractIndicator {
     id: connectionIcon
-    text: i18n("Internet Settings")
+    text: i18n("Wi-Fi settings")
 
-    icon.name: connectionIconProvider.connectionIcon
+    icon.name: "network-wireless"
 
-    PlasmaComponents.BusyIndicator {
-        id: connectingIndicator
-
-        anchors.fill: parent
-        running: connectionIconProvider.connecting
-        visible: running
-    }
-
-    PlasmaNM.ConnectionIcon {
-        id: connectionIconProvider
-    }
     onClicked: {
-        Plasmoid.openSettings("kcm_mediacenter_wifi")
+        Plasmoid.executeCommand("ember-wifi --show")
     }
 }
