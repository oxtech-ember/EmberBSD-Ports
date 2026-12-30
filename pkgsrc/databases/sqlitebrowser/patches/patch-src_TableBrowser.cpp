$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/TableBrowser.cpp.orig
+++ src/TableBrowser.cpp
@@ -1581,7 +1581,7 @@
 static QString replaceInValue(QString value, const QString& find, const QString& replace, Qt::MatchFlags flags)
 {
     // Helper function which replaces a string in another string by a third string. It uses regular expressions if told so.
-    if(flags.testFlag(Qt::MatchRegExp))
+    if(flags.testFlag(Qt::MatchRegularExpression))
     {
         QRegularExpression reg_exp(find, (flags.testFlag(Qt::MatchCaseSensitive) ? QRegularExpression::NoPatternOption : QRegularExpression::CaseInsensitiveOption));
         if(!flags.testFlag(Qt::MatchContains))
@@ -1627,7 +1627,7 @@
         flags |= Qt::MatchContains;
 
     if(ui->checkFindRegEx->isChecked())
-        flags |= Qt::MatchRegExp;
+        flags |= Qt::MatchRegularExpression;
 
     // Prepare list of columns to search in. We only search in non-hidden rows
     std::vector<int> column_list;
