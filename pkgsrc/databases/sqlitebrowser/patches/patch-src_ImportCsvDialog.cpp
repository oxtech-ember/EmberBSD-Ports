$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/ImportCsvDialog.cpp.orig
+++ src/ImportCsvDialog.cpp
@@ -401,7 +401,9 @@
         csv.setCSVProgress(new CSVImportProgress(file.size()));
 
     QTextStream tstream(&file);
+#if QT_VERSION < QT_VERSION_CHECK(6, 0, 0)
     tstream.setCodec(currentEncoding().toUtf8());
+#endif
 
     return csv.parse(rowFunction, tstream, count);
 }
@@ -886,7 +888,7 @@
     QByteArray ba = s.toUtf8();
 
     char32_t result = 0;
-    for(int i=std::min(ba.size()-1,3);i>=0;i--)
+    for(QByteArray::size_type i=std::min(ba.size()-1,QByteArray::size_type(3));i>=0;i--)
         result = (result << 8) + static_cast<unsigned char>(ba.at(i));
 
     return result;
