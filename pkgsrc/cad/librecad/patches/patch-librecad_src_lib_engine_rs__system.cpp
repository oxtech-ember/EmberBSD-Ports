--- librecad/src/lib/engine/rs_system.cpp.orig
+++ librecad/src/lib/engine/rs_system.cpp
@@ -547,7 +547,7 @@
  */
 QString RS_System::getAppDataDir() {
     QString appData =
-            QStandardPaths::writableLocation( QStandardPaths::DataLocation);
+            QStandardPaths::writableLocation( QStandardPaths::AppDataLocation);
     QDir dir( appData);
     if (!dir.exists()) {
         if (!dir.mkpath( appData))
