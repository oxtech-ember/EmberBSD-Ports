$NetBSD$

Qt 6 moved widgets classes out of QtGui. Plugin projects all include this
file after setting CONFIG += plugin, so add the Qt Widgets module to plugins.

--- common.pri.orig
+++ common.pri
@@ -6,3 +6,7 @@
 include( settings.pri )
 
+contains(CONFIG, plugin) {
+    QT += widgets
+}
+
 # Store intermedia stuff somewhere else
