$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/sql/parser/sqlite3_parser.cpp.orig
+++ src/sql/parser/sqlite3_parser.cpp
@@ -39,6 +39,7 @@
 
 
 #include "sqlite3_parser.hpp"
+#include <iterator>
 
 
 // Unqualified %code blocks.
