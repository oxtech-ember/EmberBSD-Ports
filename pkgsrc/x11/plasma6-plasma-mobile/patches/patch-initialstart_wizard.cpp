$NetBSD$

Use the native Wi-Fi action without Linux network and modem services.

--- initialstart/wizard.cpp.orig
+++ initialstart/wizard.cpp
@@ -13,8 +13,6 @@
 // TODO read distro provided config file
 const QList<QString> WIZARD_MODULE_ORDER = {QStringLiteral("org.kde.plasma.mobileinitialstart.prepare"),
                                             QStringLiteral("org.kde.plasma.mobileinitialstart.time"),
-                                            QStringLiteral("org.kde.plasma.mobileinitialstart.wifi"),
-                                            QStringLiteral("org.kde.plasma.mobileinitialstart.cellular"),
                                             QStringLiteral("org.kde.plasma.mobileinitialstart.systemnavigation"),
                                             QStringLiteral("org.kde.plasma.mobileinitialstart.finished")};
 
