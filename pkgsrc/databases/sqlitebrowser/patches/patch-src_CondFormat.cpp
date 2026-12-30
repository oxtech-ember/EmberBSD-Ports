$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/CondFormat.cpp.orig
+++ src/CondFormat.cpp
@@ -95,12 +95,12 @@
                 numeric = true;
                 val = "''";
             } else {
-                value.midRef(2).toFloat(&numeric);
+                value.mid(2).toFloat(&numeric);
                 op = value.left(2);
                 val = value.mid(2);
             }
         } else if(value.at(0) == '>' || value.at(0) == '<') {
-            value.midRef(1).toFloat(&numeric);
+            value.mid(1).toFloat(&numeric);
             op = value.at(0);
             val = value.mid(1);
         } else if(value.at(0) == '=') {
