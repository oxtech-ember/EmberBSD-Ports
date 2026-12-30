$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/RowLoader.cpp.orig
+++ src/RowLoader.cpp
@@ -1,5 +1,6 @@
 #include <QDebug>
 
+#include <QRegularExpression>
 #include "RowLoader.h"
 #include "sqlite.h"
 
@@ -220,8 +221,8 @@
         // that lazy population is disabled for more queries than necessary. We should fix this once
         // we have a parser for SELECT statements but until then it is better to disable lazy population
         // for more statements than required instead of failing to run some statements entirely.
-        if(queryTemp.contains(QRegExp("LIMIT\\s+.+\\s*((,|\\b(OFFSET)\\b)\\s*.+\\s*)?$", Qt::CaseInsensitive)) ||
-                queryTemp.contains(QRegExp("\\s(UNION)|(INTERSECT)|(EXCEPT)\\s", Qt::CaseInsensitive)))
+        if(queryTemp.contains(QRegularExpression("LIMIT\\s+.+\\s*((,|\\b(OFFSET)\\b)\\s*.+\\s*)?$", QRegularExpression::CaseInsensitiveOption)) ||
+                queryTemp.contains(QRegularExpression("\\s(UNION)|(INTERSECT)|(EXCEPT)\\s", QRegularExpression::CaseInsensitiveOption)))
             sLimitQuery = queryTemp;
         else
             sLimitQuery = queryTemp + QString(" LIMIT %1 OFFSET %2;").arg(t.row_end-t.row_begin).arg(t.row_begin);
