$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/MainWindow.cpp.orig
+++ src/MainWindow.cpp
@@ -1,4 +1,5 @@
 #include "MainWindow.h"
+#include <QRegularExpression>
 #include "ui_MainWindow.h"
 
 #include "Application.h"
@@ -1783,8 +1784,8 @@
         if(i < 9)
         {
             recentFileActs[i]->setShortcuts({
-                                                QKeySequence(static_cast<int>(Qt::CTRL + (Qt::Key_1+static_cast<unsigned int>(i)))),
-                                                QKeySequence(static_cast<int>(Qt::CTRL + Qt::SHIFT + (Qt::Key_1+static_cast<unsigned int>(i))))
+                                                QKeySequence(Qt::CTRL | (Qt::Key_1 + i)),
+                                                QKeySequence(Qt::CTRL | Qt::SHIFT | (Qt::Key_1 + i))
                                             });
         }
     }
@@ -2565,7 +2566,7 @@
 
 static void loadCondFormatMap(BrowseDataTableSettings::CondFormatMap& condFormats, QXmlStreamReader& xml, const QString& encoding)
 {
-    const QStringRef name = xml.name();
+    const auto name = xml.name();
 
     while(xml.readNext() != QXmlStreamReader::EndElement && xml.name() != name) {
         if (xml.name() == "column") {
@@ -3775,7 +3776,7 @@
     QAction* actionDuplicate = new QAction(this);
     actionDuplicate->setText(tr("Duplicate Tab"));
     connect(actionDuplicate, &QAction::triggered, this, [this, tab]() {
-        QString tab_name = ui->tabSqlAreas->tabText(tab).remove("&").remove(QRegExp(" \\(\\d+\\)$"));
+        QString tab_name = ui->tabSqlAreas->tabText(tab).remove("&").remove(QRegularExpression(" \\(\\d+\\)$"));
         QString new_tab_name;
         for(int i=1;;i++)
         {
