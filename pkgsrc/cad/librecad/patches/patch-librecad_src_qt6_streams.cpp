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
@@ -31,7 +31,7 @@
 #include <utility>
 
 #include <QRegularExpression>
-#include <QTextStream>
+#include <QFile>
 #include <QTextCodec>
 
 #include "rs_font.h"
@@ -44,6 +44,42 @@
 #include "rs_debug.h"
 
 namespace {
+    QStringList readFontLines(QFile &file, QString &encoding) {
+        const QByteArray bytes = file.readAll();
+        QTextCodec *codec = QTextCodec::codecForName("UTF-8");
+        if (bytes.startsWith(QByteArray::fromHex("0000feff"))) {
+            codec = QTextCodec::codecForName("UTF-32BE");
+        } else if (bytes.startsWith(QByteArray::fromHex("fffe0000"))) {
+            codec = QTextCodec::codecForName("UTF-32LE");
+        } else if (bytes.startsWith(QByteArray::fromHex("feff")) ||
+                   bytes.startsWith(QByteArray::fromHex("fffe"))) {
+            codec = QTextCodec::codecForName("UTF-16");
+        }
+        QString text = codec->toUnicode(bytes);
+        if (!text.isEmpty() && text.at(0).unicode() == 0xfeff) {
+            text.remove(0, 1);
+        }
+        const QStringList header = text.split('\n');
+        for (const QString &line : header) {
+            if (!line.startsWith('#')) {
+                continue;
+            }
+            const QStringList fields = line.mid(1).split(':', Qt::SkipEmptyParts);
+            if (fields.size() >= 2 && fields.at(0).trimmed().toLower() == "encoding") {
+                const QString name = fields.at(1).trimmed();
+                if (QTextCodec *declared = QTextCodec::codecForName(name.toLatin1())) {
+                    encoding = name;
+                    text = declared->toUnicode(bytes);
+                    if (!text.isEmpty() && text.at(0).unicode() == 0xfeff) {
+                        text.remove(0, 1);
+                    }
+                }
+                break;
+            }
+        }
+        return text.split('\n');
+    }
+
     // Encode a unicode character from its hexdecimal string
     // "0x20" is encoded to the character '0'
     QString charFromHex(const QString& hexCode) {
@@ -177,14 +213,18 @@
 
 
 void RS_Font::readCXF(QString path) {
-    QString line;
+    encoding = "UTF-8";
     QFile f(path);
     f.open(QIODevice::ReadOnly);
-    QTextStream ts(&f);
+    QStringList lines = readFontLines(f, encoding);
+    int lineIndex = 0;
 
     // Read line by line until we find a new letter:
-    while (!ts.atEnd()) {
-        line = ts.readLine();
+    while (lineIndex < lines.size()) {
+        QString line = lines.at(lineIndex++);
+        if (line.endsWith('\r')) {
+            line.chop(1);
+        }
 
         if (line.isEmpty())
             continue;
@@ -217,7 +257,6 @@
             } else if (identifier.toLower()=="name") {
                 names.append(value);
             } else if (identifier.toLower()=="encoding") {
-                ts.setCodec(QTextCodec::codecForName(value.toLatin1()));
                 encoding = value;
             }
         }
@@ -258,7 +297,14 @@
             QStringList coords;
             QStringList::Iterator it2;
             do {
-                line = ts.readLine();
+                if (lineIndex >= lines.size()) {
+                    line.clear();
+                    break;
+                }
+                line = lines.at(lineIndex++);
+                if (line.endsWith('\r')) {
+                    line.chop(1);
+                }
 
                 if (line.isEmpty()) {
                     continue;
@@ -316,15 +362,18 @@
 }
 
 void RS_Font::readLFF(QString path) {
-    QString line;
     QFile f(path);
     encoding = "UTF-8";
     f.open(QIODevice::ReadOnly);
-    QTextStream ts(&f);
+    QStringList lines = readFontLines(f, encoding);
+    int lineIndex = 0;
 
     // Read line by line until we find a new letter:
-    while (!ts.atEnd()) {
-        line = ts.readLine();
+    while (lineIndex < lines.size()) {
+        QString line = lines.at(lineIndex++);
+        if (line.endsWith('\r')) {
+            line.chop(1);
+        }
 
         if (line.isEmpty())
             continue;
@@ -356,7 +405,6 @@
             } else if (identifier.toLower()=="license") {
                 fileLicense = value;
             } else if (identifier.toLower()=="encoding") {
-                ts.setCodec(QTextCodec::codecForName(value.toLatin1()));
                 encoding = value;
             } else if (identifier.toLower()=="created") {
                 fileCreate = value;
@@ -376,7 +424,14 @@
 
             QStringList fontData;
             do {
-                line = ts.readLine();
+                if (lineIndex >= lines.size()) {
+                    line.clear();
+                    break;
+                }
+                line = lines.at(lineIndex++);
+                if (line.endsWith('\r')) {
+                    line.chop(1);
+                }
                 if(line.isEmpty()) break;
                 fontData.push_back(line);
             } while(true);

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

