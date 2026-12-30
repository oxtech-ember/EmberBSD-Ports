$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/Data.cpp.orig
+++ src/Data.cpp
@@ -4,7 +4,7 @@
 #include <QDateTime>
 #include <QImageReader>
 #include <QLocale>
-#include <QRegExp>
+#include <QRegularExpression>
 #include <QTextCodec>
 #include <QFile>
 
@@ -28,7 +28,7 @@
     }
 
     // Truncate to the first few bytes for quick testing
-    int testSize = quickTest? std::min(512, data.size()) : data.size();
+    int testSize = quickTest? std::min(qsizetype(512), data.size()) : data.size();
 
     // If the quick test has been requested and we have to truncate the string, we have to use
     // an approach where truncated multibyte characters are not interpreted as invalid characters.
@@ -218,7 +218,7 @@
 
             // If this is the closing quote character, switch back to normal state
             if((query.at(i) == quote) && (i == 0 || query.at(i-1) != '\\'))
-                quote = 0;
+                quote = QChar();
         }
     }
 
@@ -226,9 +226,9 @@
 
     if (oldSize != query.size()) {
         // Remove multiple line breaks that might have been created by deleting comments till the end of the line but not including the line break
-        query.replace(QRegExp("\\n+"), "\n");
+        query.replace(QRegularExpression("\\n+"), "\n");
 
         // Also remove any remaining whitespace at the end of each line
-        query.replace(QRegExp("[ \t]+\n"), "\n");
+        query.replace(QRegularExpression("[ \t]+\n"), "\n");
     }
 }
