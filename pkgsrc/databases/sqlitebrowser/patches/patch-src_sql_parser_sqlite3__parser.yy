$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/sql/parser/sqlite3_parser.yy.orig
+++ src/sql/parser/sqlite3_parser.yy
@@ -37,6 +37,7 @@
 %define parse.error verbose
 
 %code {
+	#include <iterator>
 	#include "ParserDriver.h"
 	
 	static std::string unquote_text(std::string str, char quote_char)
