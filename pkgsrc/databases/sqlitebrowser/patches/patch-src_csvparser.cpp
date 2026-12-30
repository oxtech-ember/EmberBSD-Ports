$NetBSD$

Adapt to Qt 6 and the shared JSON headers. Based on the upstream migration
in sqlitebrowser/sqlitebrowser at ffe7e576c1c0f4b46ce710a79c89b6d7d9506e62.

--- src/csvparser.cpp.orig
+++ src/csvparser.cpp
@@ -1,7 +1,11 @@
 #include "csvparser.h"
 
+#include <QByteArray>
+#include <QString>
 #include <QTextStream>
 
+#include <cstdlib>
+
 CSVParser::CSVParser(bool trimfields, char32_t fieldseparator, char32_t quotechar)
     : m_bTrimFields(trimfields)
     , m_iNumExtraBytesFieldSeparator(0)
@@ -34,7 +38,7 @@
     if(field->buffer_length >= field->buffer_max_length)
     {
         field->buffer_max_length += 64;
-        field->buffer = static_cast<char*>(realloc(field->buffer, field->buffer_max_length));
+        field->buffer = static_cast<char*>(std::realloc(field->buffer, field->buffer_max_length));
     }
 
     // Add char to the end of the buffer and increase length by one
@@ -49,7 +53,7 @@
     {
         // Increase field list size
         r.max_num_fields += 5;
-        r.fields = static_cast<CSVField*>(realloc(r.fields, r.max_num_fields*sizeof(CSVField)));
+        r.fields = static_cast<CSVField*>(std::realloc(r.fields, r.max_num_fields*sizeof(CSVField)));
 
         // Initialise the newly created field structures
         for(size_t i=r.num_fields;i<r.max_num_fields;i++)
@@ -142,8 +146,8 @@
         ~FieldBufferDealloc()
         {
             for(size_t i=0;i<m_row.max_num_fields;i++)
-                free(m_row.fields[i].buffer);
-            free(m_row.fields);
+                std::free(m_row.fields[i].buffer);
+            std::free(m_row.fields);
         }
     private:
         CSVRow& m_row;
