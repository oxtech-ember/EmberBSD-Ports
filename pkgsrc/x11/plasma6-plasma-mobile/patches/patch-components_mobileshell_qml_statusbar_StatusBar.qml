$NetBSD$

Use the native Wi-Fi action without Linux network and modem services.

--- components/mobileshell/qml/statusbar/StatusBar.qml.orig
+++ components/mobileshell/qml/statusbar/StatusBar.qml
@@ -106,13 +106,6 @@
                     clockSource: clockSource
                 }
 
-                MobileShell.SignalStrengthIndicator {
-                    Layout.fillHeight: true
-                    showLabel: true
-                    visible: !root.showTime
-                    textPixelSize: root.textPixelSize
-                }
-
                 // spacing in the middle
                 Item {
                     Layout.fillWidth: true
@@ -127,19 +120,7 @@
 
                     spacing: root.elementSpacing
 
-                    MobileShell.SignalStrengthIndicator {
-                        showLabel: false
-                        visible: root.showTime
-                        internetIndicator: internetIndicatorItem
-                        implicitHeight: mainRow.rowHeight
-                        Layout.preferredWidth: height
-                    }
                     MobileShell.BluetoothIndicator {
-                        implicitHeight: mainRow.rowHeight
-                        Layout.preferredWidth: height
-                    }
-                    MobileShell.InternetIndicator {
-                        id: internetIndicatorItem
                         implicitHeight: mainRow.rowHeight
                         Layout.preferredWidth: height
                     }
@@ -169,14 +150,6 @@
                 }
 
                 Item { Layout.fillWidth: true }
-
-                PlasmaComponents.Label {
-                    visible: root.showTime
-                    text: MobileShell.SignalStrengthInfo.label
-                    color: Kirigami.Theme.disabledTextColor
-                    font.pixelSize: root.smallerTextPixelSize
-                    horizontalAlignment: Qt.AlignRight
-                }
             }
         }
     }
