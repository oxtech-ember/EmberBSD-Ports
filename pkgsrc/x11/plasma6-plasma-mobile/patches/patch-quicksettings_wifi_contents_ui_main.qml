$NetBSD$

Use the native Wi-Fi action without Linux network and modem services.

--- quicksettings/wifi/contents/ui/main.qml.orig
+++ quicksettings/wifi/contents/ui/main.qml
@@ -1,24 +1,12 @@
 // SPDX-FileCopyrightText: 2022 Devin Lin <devin@kde.org>
 // SPDX-License-Identifier: LGPL-2.0-or-later
 
-import QtQuick 2.15
-
-import org.kde.plasma.networkmanagement as PlasmaNM
 import org.kde.plasma.private.mobileshell.quicksettingsplugin as QS
-import org.kde.plasma.private.mobileshell as MobileShell
 
 QS.QuickSetting {
-    PlasmaNM.EnabledConnections {
-        id: enabledConnections
-    }
-
-    text: i18n("Wi-Fi")
-    status: enabledConnections.wirelessEnabled ? MobileShell.NetworkInfo.wirelessStatus.wifiSSID : ""
-    icon: enabledConnections.wirelessEnabled ? "network-wireless" : "network-wireless-disconnected"
-    settingsCommand: "plasma-open-settings kcm_mobile_wifi"
-    enabled: enabledConnections.wirelessEnabled
-
-    function toggle() {
-        MobileShell.NetworkInfo.handler.enableWireless(!enabledConnections.wirelessEnabled);
-    }
+    text: i18n("Wi-Fi manager")
+    status: i18n("Tap to open")
+    icon: "network-wireless"
+    enabled: false
+    settingsCommand: "ember-wifi --show"
 }
