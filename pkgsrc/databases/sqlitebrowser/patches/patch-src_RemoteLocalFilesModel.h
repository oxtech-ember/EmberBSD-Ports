$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/RemoteLocalFilesModel.h.orig
+++ src/RemoteLocalFilesModel.h
@@ -3,7 +3,7 @@
 
 #include <QAbstractItemModel>
 
-#include <json.hpp>
+#include <nlohmann/json.hpp>
 
 class RemoteDatabase;
 
