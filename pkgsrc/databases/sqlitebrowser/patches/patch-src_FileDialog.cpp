$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/FileDialog.cpp.orig
+++ src/FileDialog.cpp
@@ -48,7 +48,7 @@
     case 2: {   // Remember last location for current session only
         QHash<QString, QVariant> lastLocations = Settings::getValue("db", "lastlocations").toHash();
 
-        return lastLocations[QString(dialogType)].toString();
+        return lastLocations[QString::number(static_cast<int>(dialogType))].toString();
     }
     case 1:     // Always use this locations
         return Settings::getValue("db", "defaultlocation").toString();
@@ -62,7 +62,7 @@
     QString dir = QFileInfo(new_path).absolutePath();
     QHash<QString, QVariant> lastLocations = Settings::getValue("db", "lastlocations").toHash();
 
-    lastLocations[QString(dialogType)] = dir;
+    lastLocations[QString::number(static_cast<int>(dialogType))] = dir;
 
     switch(Settings::getValue("db", "savedefaultlocation").toInt())
     {
