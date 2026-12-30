$NetBSD$

--- src/drawdance/libdb/dpdb/sql.h.orig
+++ src/drawdance/libdb/dpdb/sql.h
@@ -2,9 +2,7 @@
 #ifndef DPDB_SQL_H
 #define DPDB_SQL_H
 #include <dpcommon/common.h>
-// This header just includes the bundled sqlite3.h, it's just here because MSVC
-// sometimes gets distracted by some other, outdated sqlite3.h on the system.
-#include <drawpile_sqlite3.h>
+#include <sqlite3.h>
 
 
 int DP_sql_init(void);
