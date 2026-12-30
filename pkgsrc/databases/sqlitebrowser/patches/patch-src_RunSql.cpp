$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/RunSql.cpp.orig
+++ src/RunSql.cpp
@@ -1,4 +1,5 @@
 #include "RunSql.h"
+#include <QRegularExpression>
 #include "sqlite.h"
 #include "sqlitedb.h"
 #include "Data.h"
@@ -30,8 +31,8 @@
     // All replacements in the query should be made by the same amount of characters, so the positions in the file
     // for error indicators and line and column logs are not displaced.
     // Whitespace and comments are discarded by SQLite, so it is better to just let it ignore them.
-    query = query.replace(QRegExp("^(\\s*)BEGIN TRANSACTION;", Qt::CaseInsensitive), "\\1                  ");
-    query = query.replace(QRegExp("COMMIT;(\\s*)$", Qt::CaseInsensitive), "       \\1");
+    query = query.replace(QRegularExpression("^(\\s*)BEGIN TRANSACTION;", QRegularExpression::CaseInsensitiveOption), "\\1                  ");
+    query = query.replace(QRegularExpression("COMMIT;(\\s*)$", QRegularExpression::CaseInsensitiveOption), "       \\1");
 
     // Convert query to byte array which we will use from now on, starting from the determined start position and
     // until the end of the SQL code. By doing so we go further than the determined end position because in Line
