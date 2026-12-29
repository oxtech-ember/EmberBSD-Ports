$NetBSD$

Skip the Linux APN service and omit unavailable quick settings from defaults.

--- components/quicksettingsplugin/quicksettingsconfig.cpp.orig
+++ components/quicksettingsplugin/quicksettingsconfig.cpp
@@ -32,22 +32,18 @@
     // we aren't worried about quicksettings not showing up though, any that are not specified will be automatically added to the end
     return group.readEntry("enabledQuickSettings",
                            QList<QString>{QStringLiteral("org.kde.plasma.quicksetting.wifi"),
-                                          QStringLiteral("org.kde.plasma.quicksetting.mobiledata"),
                                           QStringLiteral("org.kde.plasma.quicksetting.bluetooth"),
                                           QStringLiteral("org.kde.plasma.quicksetting.flashlight"),
                                           QStringLiteral("org.kde.plasma.quicksetting.screenrotation"),
                                           QStringLiteral("org.kde.plasma.quicksetting.settingsapp"),
-                                          QStringLiteral("org.kde.plasma.quicksetting.airplanemode"),
                                           QStringLiteral("org.kde.plasma.quicksetting.audio"),
                                           QStringLiteral("org.kde.plasma.quicksetting.battery"),
-                                          QStringLiteral("org.kde.plasma.quicksetting.record"),
                                           QStringLiteral("org.kde.plasma.quicksetting.nightcolor"),
                                           QStringLiteral("org.kde.plasma.quicksetting.screenshot"),
                                           QStringLiteral("org.kde.plasma.quicksetting.powermenu"),
                                           QStringLiteral("org.kde.plasma.quicksetting.donotdisturb"),
                                           QStringLiteral("org.kde.plasma.quicksetting.caffeine"),
-                                          QStringLiteral("org.kde.plasma.quicksetting.keyboardtoggle"),
-                                          QStringLiteral("org.kde.plasma.quicksetting.hotspot")});
+                                          QStringLiteral("org.kde.plasma.quicksetting.keyboardtoggle")});
 }
 
 void QuickSettingsConfig::setEnabledQuickSettings(QList<QString> &list)
