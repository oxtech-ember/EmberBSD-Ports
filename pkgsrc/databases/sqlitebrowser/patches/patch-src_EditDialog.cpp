$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/EditDialog.cpp.orig
+++ src/EditDialog.cpp
@@ -21,7 +21,7 @@
 #include <QMenu>
 
 #include <Qsci/qsciscintilla.h>
-#include <json.hpp>
+#include <nlohmann/json.hpp>
 
 using json = nlohmann::json;
 
