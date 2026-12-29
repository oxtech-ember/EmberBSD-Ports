$NetBSD$

Open the native EmberBSD Wi-Fi manager on systems without PlasmaNM.

--- containments/homescreen/package/contents/ui/homeoverlay/ColumnActionsRow.qml.orig
+++ containments/homescreen/package/contents/ui/homeoverlay/ColumnActionsRow.qml
@@ -8,7 +8,6 @@
 import org.kde.kirigami as Kirigami
 import org.kde.bigscreen as Bigscreen
 import org.kde.plasma.plasmoid
-import org.kde.plasma.networkmanagement as PlasmaNM
 import org.kde.plasma.private.volume
 
 RowLayout {
@@ -72,16 +71,12 @@
     Bigscreen.Button {
         id: wifiButton
         flat: true
-        icon.name: connectionIconProvider.connectionIcon
+        icon.name: "network-wireless"
 
         QQC2.ToolTip.visible: focus
-        QQC2.ToolTip.text: i18n("Wi-Fi")
+        QQC2.ToolTip.text: i18n("Wi-Fi settings")
         KeyNavigation.right: shutdownButton
-        onClicked: Plasmoid.openSettings("kcm_mediacenter_wifi")
-
-        PlasmaNM.ConnectionIcon {
-            id: connectionIconProvider
-        }
+        onClicked: Plasmoid.executeCommand("ember-wifi --show")
     }
 
     Bigscreen.Button {
