$NetBSD$

--- librecad/src/src.pro.orig
+++ librecad/src/src.pro
@@ -26,7 +26,7 @@
     verbose \
     depend_includepath
 
-QT += widgets printsupport
+QT += widgets printsupport core5compat
 win32 {
     QT += concurrent
     LIBS += -lwinhttp

--- librecad/src/lib/engine/rs_font.cpp.orig
+++ librecad/src/lib/engine/rs_font.cpp
@@ -31,8 +31,10 @@
 #include <utility>
 
 #include <QRegularExpression>
-#include <QTextStream>
+#include <QFile>
 #include <QTextCodec>
+#include <QTextDecoder>
+#include <memory>
 
 #include "rs_font.h"
 #include "rs_arc.h"
@@ -44,6 +46,14 @@
 #include "rs_debug.h"
 
 namespace {
+    QString readDecodedLine(QFile &file, QTextDecoder &decoder) {
+        QString line = decoder.toUnicode(file.readLine());
+        while (line.endsWith('\n') || line.endsWith('\r')) {
+            line.chop(1);
+        }
+        return line;
+    }
+
     // Encode a unicode character from its hexdecimal string
     // "0x20" is encoded to the character '0'
     QString charFromHex(const QString& hexCode) {
@@ -180,11 +190,12 @@
     QString line;
     QFile f(path);
     f.open(QIODevice::ReadOnly);
-    QTextStream ts(&f);
+    QTextCodec *codec = QTextCodec::codecForName("UTF-8");
+    std::unique_ptr<QTextDecoder> decoder(codec->makeDecoder());
 
     // Read line by line until we find a new letter:
-    while (!ts.atEnd()) {
-        line = ts.readLine();
+    while (!f.atEnd()) {
+        line = readDecodedLine(f, *decoder);
 
         if (line.isEmpty())
             continue;
@@ -217,8 +228,10 @@
             } else if (identifier.toLower()=="name") {
                 names.append(value);
             } else if (identifier.toLower()=="encoding") {
-                ts.setCodec(QTextCodec::codecForName(value.toLatin1()));
-                encoding = value;
+                if (QTextCodec *codec = QTextCodec::codecForName(value.toLatin1())) {
+                    decoder.reset(codec->makeDecoder());
+                    encoding = value;
+                }
             }
         }
 
@@ -320,11 +333,12 @@
     QFile f(path);
     encoding = "UTF-8";
     f.open(QIODevice::ReadOnly);
-    QTextStream ts(&f);
+    QTextCodec *codec = QTextCodec::codecForName("UTF-8");
+    std::unique_ptr<QTextDecoder> decoder(codec->makeDecoder());
 
     // Read line by line until we find a new letter:
-    while (!ts.atEnd()) {
-        line = ts.readLine();
+    while (!f.atEnd()) {
+        line = readDecodedLine(f, *decoder);
 
         if (line.isEmpty())
             continue;
@@ -356,8 +370,10 @@
             } else if (identifier.toLower()=="license") {
                 fileLicense = value;
             } else if (identifier.toLower()=="encoding") {
-                ts.setCodec(QTextCodec::codecForName(value.toLatin1()));
-                encoding = value;
+                if (QTextCodec *codec = QTextCodec::codecForName(value.toLatin1())) {
+                    decoder.reset(codec->makeDecoder());
+                    encoding = value;
+                }
             } else if (identifier.toLower()=="created") {
                 fileCreate = value;
             }

--- librecad/src/lib/filters/rs_filterlff.cpp.orig
+++ librecad/src/lib/filters/rs_filterlff.cpp
@@ -27,6 +27,7 @@
 #include <fstream>
 
 #include <QTextStream>
+#include <QStringConverter>
 #include <QStringList>
 #include <QDate>
 
@@ -136,7 +137,7 @@
 
     QFile f(file);
     QTextStream ts(&f);
-    ts.setCodec("UTF-8");
+    ts.setEncoding(QStringConverter::Utf8);
     if (f.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
 
 

--- librecad/src/lib/generators/lc_xmlwriterqxmlstreamwriter.cpp.orig
+++ librecad/src/lib/generators/lc_xmlwriterqxmlstreamwriter.cpp
@@ -29,7 +29,6 @@
 	xmlWriter(new QXmlStreamWriter(&xml))
 {
 	xmlWriter->setAutoFormatting(true);
-	xmlWriter->setCodec("UTF-8");
 }
 
 LC_XMLWriterQXmlStreamWriter::~LC_XMLWriterQXmlStreamWriter() = default;

--- plugins/circletools/circletools.cpp.orig
+++ plugins/circletools/circletools.cpp
@@ -40,6 +40,7 @@
 #include <QStandardPaths>
 #include <QStringList>
 #include <QTextStream>
+#include <QStringConverter>
 #include <QVBoxLayout>
 #include <QtAlgorithms>
 #include <QtGlobal>
@@ -77,7 +78,7 @@
     if (!f.open(QIODevice::WriteOnly | QIODevice::Append | QIODevice::Text)) return;
 
     QTextStream ts(&f);
-    ts.setCodec("UTF-8");
+    ts.setEncoding(QStringConverter::Utf8);
     ts << QDateTime::currentDateTime().toString(QStringLiteral("yyyy-MM-dd HH:mm:ss.zzz"))
        << " " << line << "\n";
 }

--- plugins/picfile/picfile.cpp.orig
+++ plugins/picfile/picfile.cpp
@@ -11,6 +11,7 @@
 /*  along with this program.  If not, see <http://www.gnu.org/licenses/>.    */
 /*****************************************************************************/
 
+#include <QRegularExpression>
 #include <QtPlugin>
 #include <QPicture>
 #include <QPainter>
@@ -326,7 +327,7 @@
                             return;
                         }
                         txt.remove ( txt.size()-3, 3);
-                        txt.remove (QRegExp("^.*fR"));
+                        txt.remove (QRegularExpression("^.*fR"));
                         // printf("process line: %s: %s\n",rline.at(2).toStdString().c_str(),txt.toStdString().c_str() );
                         drawText(x, y, txt, rline.at(3));
                     }

--- plugins/divide/divide.cpp.orig
+++ plugins/divide/divide.cpp
@@ -16,7 +16,6 @@
 
 #include <QtGui>
 #include <QApplication>
-#include <QDesktopWidget>
 #include <QDialog>
 #include <QGroupBox>
 #include <QDialogButtonBox>

--- plugins/divide/dividedlg.cpp.orig
+++ plugins/divide/dividedlg.cpp
@@ -12,7 +12,6 @@
 
 #include <QtGui>
 #include <QApplication>
-#include <QDesktopWidget>
 #include <QDialog>
 #include <QGroupBox>
 #include <QDialogButtonBox>

