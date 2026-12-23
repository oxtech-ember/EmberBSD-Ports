$NetBSD$

Use the Qt 6 UTF-8 text stream encoding.
Origin: EmberBSD (AI-assisted).

--- src/tabmanager.cc.orig
+++ src/tabmanager.cc
@@ -4,4 +4,5 @@
 #include <QSaveFile>
 #include <QShortcut>
+#include <QStringConverter>
 #include <QTextStream>
 #include <QMessageBox>
@@ -539,5 +540,5 @@
         else {
             QTextStream reader(&file);
-            reader.setCodec("UTF-8");
+            reader.setEncoding(QStringConverter::Utf8);
             auto text = reader.readAll();
             LOG(message_group::None,Location::NONE,"","Loaded design '%1$s'.",editor->filepath.toLocal8Bit().constData());
@@ -656,5 +657,5 @@

 	QTextStream writer(&file);
-	writer.setCodec("UTF-8");
+	writer.setEncoding(QStringConverter::Utf8);
 	writer << edt->toPlainText();
 	writer.flush();
