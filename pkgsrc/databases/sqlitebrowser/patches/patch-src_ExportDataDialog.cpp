$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/ExportDataDialog.cpp.orig
+++ src/ExportDataDialog.cpp
@@ -11,7 +11,7 @@
 #include <QTextStream>
 #include <QMessageBox>
 #include <QTextCodec>
-#include <json.hpp>
+#include <nlohmann/json.hpp>
 
 using json = nlohmann::json;
 
@@ -33,8 +33,8 @@
 
     // Retrieve the saved dialog preferences
     ui->checkHeader->setChecked(Settings::getValue("exportcsv", "firstrowheader").toBool());
-    setSeparatorChar(Settings::getValue("exportcsv", "separator").toInt());
-    setQuoteChar(Settings::getValue("exportcsv", "quotecharacter").toInt());
+    setSeparatorChar(QChar(Settings::getValue("exportcsv", "separator").toInt()));
+    setQuoteChar(QChar(Settings::getValue("exportcsv", "quotecharacter").toInt()));
     setNewLineString(Settings::getValue("exportcsv", "newlinecharacters").toString());
     ui->checkPrettyPrint->setChecked(Settings::getValue("exportjson", "prettyprint").toBool());
 
