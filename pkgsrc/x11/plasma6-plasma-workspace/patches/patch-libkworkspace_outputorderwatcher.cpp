$NetBSD$

Use the named Qt outputs on compositors without the KDE order protocol.
An active extension must still wait for the complete order from KWin.

--- libkworkspace/outputorderwatcher.cpp.orig
+++ libkworkspace/outputorderwatcher.cpp
@@ -10,6 +10,7 @@
 #include <version>
 
 #include <QGuiApplication>
+#include <QScreen>
 
 #include "qwayland-kde-output-order-v1.h"
 #include <QtWaylandClient/QWaylandClientExtension>
@@ -69,7 +70,18 @@
 
 QStringList OutputOrderWatcher::outputOrder() const
 {
-    return d->m_outputOrder;
+    if (d->isActive()) {
+        return d->m_outputOrder;
+    }
+
+    QStringList names;
+    const auto screens = QGuiApplication::screens();
+    for (QScreen *screen : screens) {
+        if (!screen->name().isEmpty()) {
+            names.append(screen->name());
+        }
+    }
+    return names;
 }
 
 #include "outputorderwatcher.moc"
