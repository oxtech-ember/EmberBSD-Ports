$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/RemoteModel.h.orig
+++ src/RemoteModel.h
@@ -4,7 +4,7 @@
 #include <QAbstractItemModel>
 #include <QUrl>
 
-#include <json.hpp>
+#include <nlohmann/json.hpp>
 
 // List of fields stored in the JSON data
 enum RemoteModelColumns
