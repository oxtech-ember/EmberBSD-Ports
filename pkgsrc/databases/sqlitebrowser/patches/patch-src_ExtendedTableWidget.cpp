$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/ExtendedTableWidget.cpp.orig
+++ src/ExtendedTableWidget.cpp
@@ -1,4 +1,5 @@
 #include "ExtendedTableWidget.h"
+#include <QRegularExpression>
 #include "sqlitetablemodel.h"
 #include "FilterTableHeader.h"
 #include "sql/sqlitetypes.h"
@@ -58,43 +59,47 @@
 
     result.push_back(BufferRow());
 
-    QRegExp re("(\"(?:[^\t\"]+|\"\"[^\"]*\"\")*)\"|(\t|\r?\n)");
+    const static QRegularExpression re("(\"(?:[^\t\"]+|\"\"[^\"]*\"\")*)\"|(\t|\r?\n)", QRegularExpression::DotMatchesEverythingOption);
     int offset = 0;
     int whitespace_offset = 0;
 
+    const auto nomalize_text = [](QString &&text) {
+        const static QRegularExpression re_between_quotes(QRegularExpression::anchoredPattern("\".*\""));
+        if (re_between_quotes.match(text).hasMatch()) {
+            text = text.mid(1, text.length() - 2);
+        }
+        text.replace("\"\"", "\"")  // replace double quote with a single quote
+            .replace(char(0x01), '\t') // libreoffice converts "tab" in the text with "SOH(0x01)", convert it back
+            ;
+        return text.toUtf8();
+    };
+
     while (offset >= 0) {
-        QString text;
-        int pos = re.indexIn(clipboard, offset);
+        const QRegularExpressionMatch match = re.match(clipboard, offset, QRegularExpression::PartialPreferFirstMatch);
+        const int pos = match.capturedStart(0);
         if (pos < 0) {
             // insert everything that left
-            text = clipboard.mid(whitespace_offset);
-            if(QRegExp("\".*\"").exactMatch(text))
-                text = text.mid(1, text.length() - 2);
-            text.replace("\"\"", "\"");
-            result.back().push_back(text.toUtf8());
+            result.back().push_back(nomalize_text(clipboard.mid(whitespace_offset)));
             break;
         }
 
-        if (re.pos(2) < 0) {
-            offset = pos + re.cap(1).length() + 1;
+        if (match.capturedStart(2) < 0) {
+            offset = pos + match.capturedLength(1) + 1;
             continue;
         }
 
-        QString ws = re.cap(2);
         // if two whitespaces in row - that's an empty cell
         if (!(pos - whitespace_offset)) {
             result.back().push_back(QByteArray());
         } else {
-            text = clipboard.mid(whitespace_offset, pos - whitespace_offset);
-            if(QRegExp("\".*\"").exactMatch(text))
-                text = text.mid(1, text.length() - 2);
-            text.replace("\"\"", "\"");
-            result.back().push_back(text.toUtf8());
+            result.back().push_back(nomalize_text(clipboard.mid(whitespace_offset, pos - whitespace_offset)));
         }
 
-        if (ws.endsWith("\n"))
+        const QString ws = match.captured(2);
+        if (ws.endsWith("\n")) {
             // create new row
             result.push_back(BufferRow());
+        }
 
         whitespace_offset = offset = pos + ws.length();
     }
@@ -919,7 +924,7 @@
     // When Containing filter is requested (empty operator) and the value starts with
     // an operator character, the character is escaped.
     if (filterOperator.isEmpty())
-        value.replace(QRegExp("^(<|>|=|/)"), Settings::getValue("databrowser", "filter_escape").toString() + QString("\\1"));
+        value.replace(QRegularExpression("^(<|>|=|/)"), Settings::getValue("databrowser", "filter_escape").toString() + QString("\\1"));
 
     // If binary operator, the cell data is used as first value and
     // the second value must be added by the user.
