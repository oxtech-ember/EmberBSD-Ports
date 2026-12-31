$NetBSD$

Declare the owning pointer and its container in the header that uses them.
Qt headers do not guarantee these declarations with libc++.

--- src/app/qgscustomization.h.orig
+++ src/app/qgscustomization.h
@@ -22,5 +22,7 @@
 #include "qgis_app.h"
 
+#include <memory>
+#include <vector>
 #include <QDomDocument>
 #include <QIcon>
 #include <QMap>
