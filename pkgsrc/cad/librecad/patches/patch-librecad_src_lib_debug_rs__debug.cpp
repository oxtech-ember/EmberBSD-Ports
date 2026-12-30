$NetBSD$

Include the public Qt 6 device type before using its open flags.

--- librecad/src/lib/debug/rs_debug.cpp.orig
+++ librecad/src/lib/debug/rs_debug.cpp
@@ -31,6 +31,7 @@
 #include <string_view>
 
 #include <QDateTime>
+#include <QIODevice>
 #include <QString>
 #include <QTextStream>
 
@@ -44,7 +45,7 @@
 struct RS_Debug::LogStream::StreamImpl : public QTextStream {
     StreamImpl(RS_Debug::RS_DebugLevel level) :
 #if QT_VERSION >= QT_VERSION_CHECK(6, 0, 0)
-        QTextStream{&m_string, QBaseIODevice::WriteOnly}
+        QTextStream{&m_string, QIODevice::WriteOnly}
 #else
         QTextStream{&m_string, QIODevice::WriteOnly}
 #endif
