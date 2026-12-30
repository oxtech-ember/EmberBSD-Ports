$NetBSD$

--- librecad/src/ui/qg_layerwidget.cpp.orig
+++ librecad/src/ui/qg_layerwidget.cpp
@@ -25,6 +25,7 @@
 **
 **********************************************************************/
 
+#include <QRegularExpression>
 #include "lc_icon.h"
 #include "qg_layerwidget.h"
 #include "qg_actionhandler.h"
@@ -524,18 +525,16 @@
  * Called when reg-expresion matchLayerName->text changed
  */
 void QG_LayerWidget::slotUpdateLayerList() {
-    QRegExp rx("");
-    int pos=0;
+    QRegularExpression rx;
     QString  s, n;
 
     n=matchLayerName->text();
-    rx.setPattern(n);
-    rx.setPatternSyntax(QRegExp::WildcardUnix);
+    rx.setPattern(QRegularExpression::wildcardToRegularExpression(n, QRegularExpression::UnanchoredWildcardConversion | QRegularExpression::NonPathWildcardConversion));
 
     for (unsigned int i=0; i<layerList->count() ; i++) {
         s=layerModel->getLayer(i)->getName();
-        int f=rx.indexIn(s, pos);
-        if ( !f ) {
+        const QRegularExpressionMatch match = rx.match(s);
+        if (match.hasMatch() && match.capturedStart() == 0) {
             layerView->showRow(i);
             layerModel->getLayer(i)->visibleInLayerList(true);
         } else {
--- librecad/src/ui/qg_blockwidget.cpp.orig
+++ librecad/src/ui/qg_blockwidget.cpp
@@ -25,6 +25,7 @@
 **
 **********************************************************************/
 
+#include <QRegularExpression>
 #include "lc_icon.h"
 #include <algorithm>
 
@@ -456,20 +457,18 @@
         return;
     }
 
-    QRegExp rx("");
-    int pos = 0;
+    QRegularExpression rx;
     QString s, n;
 
     n = matchBlockName->text();
-    rx.setPattern(n);
-    rx.setPatternSyntax(QRegExp::WildcardUnix);
+    rx.setPattern(QRegularExpression::wildcardToRegularExpression(n, QRegularExpression::UnanchoredWildcardConversion | QRegularExpression::NonPathWildcardConversion));
 
     for (int i = 0; i < blockList->count(); i++) {
         RS_Block* block = blockModel->getBlock(i);
         if (!block) continue;
         s = block->getName();
-        int f = rx.indexIn(s, pos);
-        if (!f) {
+        const QRegularExpressionMatch match = rx.match(s);
+        if (match.hasMatch() && match.capturedStart() == 0) {
             blockView->showRow(i);
             blockModel->getBlock(i)->visibleInBlockList(true);
         } else {
--- librecad/src/ui/lc_layertreemodel.cpp.orig
+++ librecad/src/ui/lc_layertreemodel.cpp
@@ -22,6 +22,7 @@
 **
 **********************************************************************/
 
+#include <QRegularExpression>
 #include <QApplication>
 #include <QColor>
 #include <QFile>
@@ -1063,7 +1064,6 @@
 //   call... ok so far, it should not be called externally other than from widget.
 
     filteringRegexp.setPattern(regexp);
-    //filteringRegexp.setPatternSyntax(QRegExp::WildcardUnix);
     hasRegexp = !regexp.trimmed().isEmpty();
     regexpHighlightMode = highlightMode;
 }
--- librecad/src/cmd/rs_commands.cpp.orig
+++ librecad/src/cmd/rs_commands.cpp
@@ -27,6 +27,7 @@
 
 #include<vector>
 
+#include <QRegularExpression>
 #include <QObject>
 #include <QTextStream>
 
@@ -1306,9 +1307,9 @@
                 if (line.isEmpty() || line.at(0)=='#' ) continue;
                 // Read alias
 #if QT_VERSION >= QT_VERSION_CHECK(5, 15, 0)
-                QStringList txtList = line.split(QRegExp(R"(\s)"),Qt::SkipEmptyParts);
+                QStringList txtList = line.split(QRegularExpression(R"(\s)"),Qt::SkipEmptyParts);
 #else
-                QStringList txtList = line.split(QRegExp(R"(\s)"),QString::SkipEmptyParts);
+                QStringList txtList = line.split(QRegularExpression(R"(\s)"),QString::SkipEmptyParts);
 #endif
                 if (txtList.size()> 1) {
                     //                    qDebug()<<"reading: "<<txtList.at(0)<<"\t"<< txtList.at(1);
@@ -1413,7 +1414,7 @@
     if(!(code.startsWith(g_FnPrefix) ||
          code.startsWith(g_AltPrefix) ||
          code.startsWith(g_MetaPrefix))) {
-    	if(code.size() < 1 || code.contains(QRegExp("^[a-z].*",Qt::CaseInsensitive)) == false )
+    	if(code.size() < 1 || code.contains(QRegularExpression("^[a-z].*", QRegularExpression::CaseInsensitiveOption)) == false )
             return RS2::ActionNone;
         c = code.toLower();
     } else {
@@ -1421,7 +1422,7 @@
     }
 
 
-    //    std::cout<<"regex: "<<qPrintable(c)<<" matches: "<< c.contains(QRegularExpression("^[a-z].*",Qt::CaseInsensitive))<<std::endl;
+    //    std::cout<<"regex: "<<qPrintable(c)<<" matches: "<< c.contains(QRegularExpression("^[a-z].*", QRegularExpression::CaseInsensitiveOption))<<std::endl;
     //    std::cout<<"RS2::ActionType RS_Commands::keycodeToAction("<<qPrintable(c)<<")"<<std::endl;
 
     auto it = m_shortCommands.find(c);
--- librecad/src/main/qc_applicationwindow.cpp.orig
+++ librecad/src/main/qc_applicationwindow.cpp
@@ -46,7 +46,7 @@
 #include <QPointer>
 #include <QPrinter>
 #include <QPrintDialog>
-#include <QRegExp>
+#include <QRegularExpression>
 #include <QResizeEvent>
 #include <QScreen>
 #include <QScopedValueRollback>
@@ -2976,7 +2976,7 @@
             QString format = "";
             int i = filter.indexOf("(*.");
             if (i!=-1) {
-                int i2 = filter.indexOf(QRegExp("[) ]"), i);
+                int i2 = filter.indexOf(QRegularExpression("[) ]"), i);
                 format = filter.mid(i+3, i2-(i+3));
                 format = format.toUpper();
             }
--- librecad/src/main/main.cpp.orig
+++ librecad/src/main/main.cpp
@@ -26,6 +26,7 @@
 ** This copyright notice MUST APPEAR in all copies of the script!
 **
 **********************************************************************/
+#include <QRegularExpression>
 #include <clocale>
 #include "main.h"
 
@@ -151,14 +152,14 @@
             // to control the level of debugging output use --debug with level 0-6, e.g. --debug3
             // for a list of debug levels use --debug?
             // if no level follows, the debugging level is set
-            argstr.remove(QRegExp("^"+lpDebugSwitch0));
-            argstr.remove(QRegExp("^"+lpDebugSwitch1));
+            argstr.remove(QRegularExpression("^"+lpDebugSwitch0));
+            argstr.remove(QRegularExpression("^"+lpDebugSwitch1));
             char level;
             if(argstr.size()==0)
             {
                 if(i+1<argc)
                 {
-                    if(QRegExp("\\d*").exactMatch(argv[i+1]))
+                    if(QRegularExpression(R"(\A\d*\z)").match(QString::fromLocal8Bit(argv[i+1])).hasMatch())
                     {
                         ++i;
                         qDebug()<<"reading "<<argv[i]<<" as debugging level";
--- librecad/src/lib/filters/rs_filterjww.cpp.orig
+++ librecad/src/lib/filters/rs_filterjww.cpp
@@ -24,6 +24,7 @@
 **
 **********************************************************************/
 
+#include <QRegularExpression>
 #include <QTextCodec>
 #include "rs_filterjww.h"
 
@@ -487,7 +488,7 @@
 QString RS_FilterJWW::getDXFEncoding() {
 
     QString acadver=variables.getString("$ACADVER", "");
-    acadver.replace(QRegExp("[a-zA-Z]"), "");
+    acadver.replace(QRegularExpression("[a-zA-Z]"), "");
     bool ok;
     int version=acadver.toInt(&ok);
 
@@ -3086,28 +3087,28 @@
     }
 
     // Line feed:
-    res = res.replace(QRegExp("\\\\P"), "\n");
+    res = res.replace(QRegularExpression("\\\\P"), "\n");
     // Space:
-    res = res.replace(QRegExp("\\\\~"), " ");
+    res = res.replace(QRegularExpression("\\\\~"), " ");
     // diameter:
-    res = res.replace(QRegExp("%%c"), QChar(0x2205));
+    res = res.replace(QRegularExpression("%%c"), QChar(0x2205));
     // degree:
-    res = res.replace(QRegExp("%%d"), QChar(0x00B0));
+    res = res.replace(QRegularExpression("%%d"), QChar(0x00B0));
     // plus/minus
-    res = res.replace(QRegExp("%%p"), QChar(0x00B1));
+    res = res.replace(QRegularExpression("%%p"), QChar(0x00B1));
 
     // Unicode characters:
     QString cap = "";
     int uCode = 0;
     bool ok = false;
     do {
-        QRegExp regexp("\\\\U\\+[0-9A-Fa-f]{4,4}");
-        regexp.indexIn(res);
-        cap = regexp.cap();
-        if (!cap.isNull()) {
+        QRegularExpression regexp("\\\\U\\+[0-9A-Fa-f]{4,4}");
+        const QRegularExpressionMatch match = regexp.match(res);
+        cap = match.hasMatch() ? match.captured() : QString{};
+        if (match.hasMatch()) {
             uCode = cap.right(4).toInt(&ok, 16);
             // workaround for Qt 3.0.x:
-            res.replace(QRegExp("\\\\U\\+" + cap.right(4)), QChar(uCode));
+            res.replace(QRegularExpression("\\\\U\\+" + cap.right(4)), QChar(uCode));
             // for Qt 3.1:
             //res.replace(cap, QChar(uCode));
         }
@@ -3119,13 +3120,13 @@
 //    uCode = 0;
     ok = false;
     do {
-        QRegExp regexp("%%[0-9]{3,3}");
-        regexp.indexIn(res);
-        cap = regexp.cap();
-        if (!cap.isNull()) {
+        QRegularExpression regexp("%%[0-9]{3,3}");
+        const QRegularExpressionMatch match = regexp.match(res);
+        cap = match.hasMatch() ? match.captured() : QString{};
+        if (match.hasMatch()) {
             uCode = cap.right(3).toInt(&ok, 10);
             // workaround for Qt 3.0.x:
-            res.replace(QRegExp("%%" + cap.right(3)), QChar(uCode));
+            res.replace(QRegularExpression("%%" + cap.right(3)), QChar(uCode));
             // for Qt 3.1:
             //res.replace(cap, QChar(uCode));
         }
@@ -3133,7 +3134,7 @@
     while (!cap.isNull());
 
     // Ignore font tags:
-    res = res.replace(QRegExp("\\\\f[0-9A-Za-z| ]{0,};"), "");
+    res = res.replace(QRegularExpression("\\\\f[0-9A-Za-z| ]{0,};"), "");
 
     // Ignore {}
     res = res.replace("\\{", "#curly#");
--- librecad/src/lib/filters/rs_filterdxf.cpp.orig
+++ librecad/src/lib/filters/rs_filterdxf.cpp
@@ -25,6 +25,7 @@
 **********************************************************************/
 
 
+#include <QRegularExpression>
 #include "rs_filterdxf.h"
 
 #include <stdio.h>
@@ -145,7 +146,7 @@
 QString RS_FilterDXF::getDXFEncoding() {
 
     QString acadver=variables.getString("$ACADVER", "");
-    acadver.replace(QRegExp("[a-zA-Z]"), "");
+    acadver.replace(QRegularExpression("[a-zA-Z]"), "");
     bool ok;
     int version=acadver.toInt(&ok);
 
@@ -3068,28 +3069,28 @@
     }
 
     // Line feed:
-    res = res.replace(QRegExp("\\\\P"), "\n");
+    res = res.replace(QRegularExpression("\\\\P"), "\n");
     // Space:
-    res = res.replace(QRegExp("\\\\~"), " ");
+    res = res.replace(QRegularExpression("\\\\~"), " ");
     // diameter:
-    res = res.replace(QRegExp("%%c"), QChar(0x2205));
+    res = res.replace(QRegularExpression("%%c"), QChar(0x2205));
     // degree:
-    res = res.replace(QRegExp("%%d"), QChar(0x00B0));
+    res = res.replace(QRegularExpression("%%d"), QChar(0x00B0));
     // plus/minus
-    res = res.replace(QRegExp("%%p"), QChar(0x00B1));
+    res = res.replace(QRegularExpression("%%p"), QChar(0x00B1));
 
     // Unicode characters:
     QString cap = "";
     int uCode = 0;
     bool ok = false;
     do {
-        QRegExp regexp("\\\\U\\+[0-9A-Fa-f]{4,4}");
-        regexp.indexIn(res);
-        cap = regexp.cap();
-        if (!cap.isNull()) {
+        QRegularExpression regexp("\\\\U\\+[0-9A-Fa-f]{4,4}");
+        const QRegularExpressionMatch match = regexp.match(res);
+        cap = match.hasMatch() ? match.captured() : QString{};
+        if (match.hasMatch()) {
             uCode = cap.right(4).toInt(&ok, 16);
             // workaround for Qt 3.0.x:
-            res.replace(QRegExp("\\\\U\\+" + cap.right(4)), QChar(uCode));
+            res.replace(QRegularExpression("\\\\U\\+" + cap.right(4)), QChar(uCode));
             // for Qt 3.1:
             //res.replace(cap, QChar(uCode));
         }
@@ -3101,13 +3102,13 @@
     uCode = 0;
     ok = false;
     do {
-        QRegExp regexp("%%[0-9]{3,3}");
-        regexp.indexIn(res);
-        cap = regexp.cap();
-        if (!cap.isNull()) {
+        QRegularExpression regexp("%%[0-9]{3,3}");
+        const QRegularExpressionMatch match = regexp.match(res);
+        cap = match.hasMatch() ? match.captured() : QString{};
+        if (match.hasMatch()) {
             uCode = cap.right(3).toInt(&ok, 10);
             // workaround for Qt 3.0.x:
-            res.replace(QRegExp("%%" + cap.right(3)), QChar(uCode));
+            res.replace(QRegularExpression("%%" + cap.right(3)), QChar(uCode));
             // for Qt 3.1:
             //res.replace(cap, QChar(uCode));
         }
@@ -3115,7 +3116,7 @@
     while (!cap.isNull());
 
     // Ignore font tags:
-    res = res.replace(QRegExp("\\\\f[0-9A-Za-z| ]{0,};"), "");
+    res = res.replace(QRegularExpression("\\\\f[0-9A-Za-z| ]{0,};"), "");
 
     // Ignore {}
     res = res.replace("\\{", "#curly#");
--- librecad/src/lib/filters/rs_filterdxfrw.cpp.orig
+++ librecad/src/lib/filters/rs_filterdxfrw.cpp
@@ -24,6 +24,7 @@
 **********************************************************************/
 
 #include<cstdlib>
+#include <QRegularExpression>
 #include <QStringList>
 #include <QTextCodec>
 
@@ -1417,7 +1418,7 @@
 		graphic->addVariable("$PDSIZE", LC_DEFAULTS_PDSize, DXF_FORMAT_GC_VarName);
 
     QString acadver = versionStr = graphic->getVariableString("$ACADVER", "");
-    acadver.replace(QRegExp("[a-zA-Z]"), "");
+    acadver.replace(QRegularExpression("[a-zA-Z]"), "");
     bool ok;
     version=acadver.toInt(&ok);
     if (!ok) { version = 1021;}
@@ -3895,17 +3896,17 @@
     res.append(data.mid(j));
 
     // Line feed:
-    res = res.replace(QRegExp("\\\\P"), "\n");
+    res = res.replace(QRegularExpression("\\\\P"), "\n");
     // Space:
-    res = res.replace(QRegExp("\\\\~"), " ");
+    res = res.replace(QRegularExpression("\\\\~"), " ");
     // Tab:
-    res = res.replace(QRegExp("\\^I"), "    ");//RLZ: change 4 spaces for \t when mtext have support for tab
+    res = res.replace(QRegularExpression("\\^I"), "    ");//RLZ: change 4 spaces for \t when mtext have support for tab
     // diameter:
-    res = res.replace(QRegExp("%%[cC]"), QChar(0x2300));//RLZ: Empty_set is 0x2205, diameter is 0x2300 need to add in all fonts
+    res = res.replace(QRegularExpression("%%[cC]"), QChar(0x2300));//RLZ: Empty_set is 0x2205, diameter is 0x2300 need to add in all fonts
     // degree:
-    res = res.replace(QRegExp("%%[dD]"), QChar(0x00B0));
+    res = res.replace(QRegularExpression("%%[dD]"), QChar(0x00B0));
     // plus/minus
-    res = res.replace(QRegExp("%%[pP]"), QChar(0x00B1));
+    res = res.replace(QRegularExpression("%%[pP]"), QChar(0x00B1));
 
     return res;
 }
--- librecad/src/lib/filters/rs_filterdxf1.cpp.orig
+++ librecad/src/lib/filters/rs_filterdxf1.cpp
@@ -25,6 +25,7 @@
 **********************************************************************/
 
 #include<cstdlib>
+#include <QRegularExpression>
 #include <limits>
 #include <memory>
 #include "rs_filterdxfrw.h"
@@ -614,11 +615,11 @@
                                     //}
                                     break;
                                 case 10:  // X1
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vx1 = dxfLine.toDouble();
                                     break;
                                 case 20:  // Y1
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vy1 = dxfLine.toDouble();
                                     break;
                                 case 39:  // Thickness
@@ -666,19 +667,19 @@
                                     //}
                                     break;
                                 case 10:  // X1
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vx1 = dxfLine.toDouble();
                                     break;
                                 case 20:  // Y1
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vy1 = dxfLine.toDouble();
                                     break;
                                 case 11:  // X2
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vx2 = dxfLine.toDouble();
                                     break;
                                 case 21:  // Y2
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vy2 = dxfLine.toDouble();
                                     break;
                                 case 39:  // Thickness
@@ -728,23 +729,23 @@
                                     //}
                                     break;
                                 case 10:  // Centre X
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vcx = dxfLine.toDouble();
                                     break;
                                 case 20:  // Centre Y
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vcy = dxfLine.toDouble();
                                     break;
                                 case 40:  // Radius
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vcr = dxfLine.toDouble();
                                     break;
                                 case 50:  // Start Angle
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     va1 = RS_Math::correctAngle(dxfLine.toDouble()/ARAD);
                                     break;
                                 case 51:  // End Angle
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     va2 = RS_Math::correctAngle(dxfLine.toDouble()/ARAD);
                                     break;
                                 case 39:  // Thickness
@@ -793,15 +794,15 @@
                                     //}
                                     break;
                                 case 10:  // Centre X
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vcx = dxfLine.toDouble();
                                     break;
                                 case 20:  // Centre Y
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vcy = dxfLine.toDouble();
                                     break;
                                 case 40:  // Radius
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vcr = dxfLine.toDouble();
                                     break;
                                 case 39:  // Thickness
@@ -1002,15 +1003,15 @@
                                     break;
 
                                 case 10:  // X1
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vx1 = dxfLine.toDouble();
                                     break;
                                 case 20:  // Y1
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vy1 = dxfLine.toDouble();
                                     break;
                                 case 40:  // height
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vheight = dxfLine.toDouble();
                                     /*if(!codeSeven) {
                                         vletterspace = vheight*0.2;
@@ -1018,7 +1019,7 @@
                                 }*/
                                     break;
                                 case 50:  // angle
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     vtextAng = dxfLine.toDouble() / ARAD;
                                     break;
                                 case 72:  {// alignment
@@ -1096,7 +1097,7 @@
                                     if(dimText==" " || dimText==";;")
                                         dimText="";
 
-                                    //else dimText.replace(QRegExp("%%c"), "¯");
+                                    //else dimText.replace(QRegularExpression("%%c"), "¯");
                                     else
                                         strDecodeDxfString(dimText);
                                     break;
@@ -1113,51 +1114,51 @@
                                     //}
                                     break;
                                 case 10:  // line position x
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v10 = dxfLine.toDouble();
                                     break;
                                 case 20:  // line position y
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v20 = dxfLine.toDouble();
                                     break;
                                 case 13:  // X1
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v13 = dxfLine.toDouble();
                                     break;
                                 case 23:  // Y1
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v23 = dxfLine.toDouble();
                                     break;
                                 case 14:  // X2
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v14 = dxfLine.toDouble();
                                     break;
                                 case 24:  // Y2
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v24 = dxfLine.toDouble();
                                     break;
                                 case 15:  // X3
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v15 = dxfLine.toDouble();
                                     break;
                                 case 25:  // Y3
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v25 = dxfLine.toDouble();
                                     break;
                                 case 16:  // X4
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v16 = dxfLine.toDouble();
                                     break;
                                 case 26:  // Y4
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v26 = dxfLine.toDouble();
                                     break;
                                 case 40:
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v40 = dxfLine.toDouble();
                                     break;
                                 case 50:
-                                    dxfLine.replace( QRegExp(","), "." );
+                                    dxfLine.replace( QRegularExpression(","), "." );
                                     v50 = dxfLine.toDouble();
                                     break;
                                 case 70:  // Typ
@@ -1444,19 +1445,19 @@
                                   //}
                                   break;
                                 case 10:  // Start point/center of boundary line/arc
-                                  dxfLine.replace( QRegExp(","), "." );
+                                  dxfLine.replace( QRegularExpression(","), "." );
                                   v10=dxfLine.toDouble();
                                   break;
                                 case 20:  // Start point/center of boundary line/arc
-                                  dxfLine.replace( QRegExp(","), "." );
+                                  dxfLine.replace( QRegularExpression(","), "." );
                                   v20=dxfLine.toDouble();
                                   break;
                                 case 11:  // End point of boundary line
-                                  dxfLine.replace( QRegExp(","), "." );
+                                  dxfLine.replace( QRegularExpression(","), "." );
                                   v11=dxfLine.toDouble();
                                   break;
                                 case 21:  // End point of boundary line
-                                  dxfLine.replace( QRegExp(","), "." );
+                                  dxfLine.replace( QRegularExpression(","), "." );
                                   v21=dxfLine.toDouble();
                                   if(nextObjectTyp==T_LINE) {
                                     int elnu=graphic->addLine(v10, v20, v11, v21, currentLayerNum, add);
@@ -1464,15 +1465,15 @@
                                   }
                                   break;
                                 case 40:  // Radius of boundary entity
-                                  dxfLine.replace( QRegExp(","), "." );
+                                  dxfLine.replace( QRegularExpression(","), "." );
                                   v40=dxfLine.toDouble();
                                   break;
                                 case 50:  // Start angle
-                                  dxfLine.replace( QRegExp(","), "." );
+                                  dxfLine.replace( QRegularExpression(","), "." );
                                   v50=dxfLine.toDouble();
                                   break;
                                 case 51:  // End angle
-                                  dxfLine.replace( QRegExp(","), "." );
+                                  dxfLine.replace( QRegularExpression(","), "." );
                                   v51=dxfLine.toDouble();
                                   break;
                                 case 73:  // Counterclockwise?
@@ -1491,7 +1492,7 @@
                                   }
                                   break;
                                 case 41:  // Scale
-                                  dxfLine.replace( QRegExp(","), "." );
+                                  dxfLine.replace( QRegularExpression(","), "." );
                                   patternScale=dxfLine.toDouble();
                                   break;
                                 case 52:  // Angle
@@ -1854,10 +1855,10 @@
 void RS_FilterDXF1::strDecodeDxfString(QString& str) {
     if (str.isEmpty())
         return;
-    str.replace(QRegExp("%%c"), QChar(0xF8)); // Diameter
-    str.replace(QRegExp("%%d"), QChar(0xB0)); // Degree
-    str.replace(QRegExp("%%p"), QChar(0xB1)); // Plus/minus
-    str.replace(QRegExp("\\\\[pP]"), QChar('\n'));
+    str.replace(QRegularExpression("%%c"), QChar(0xF8)); // Diameter
+    str.replace(QRegularExpression("%%d"), QChar(0xB0)); // Degree
+    str.replace(QRegularExpression("%%p"), QChar(0xB1)); // Plus/minus
+    str.replace(QRegularExpression("\\\\[pP]"), QChar('\n'));
 }
 
 
--- librecad/src/lib/math/rs_math.cpp.orig
+++ librecad/src/lib/math/rs_math.cpp
@@ -428,8 +428,8 @@
 
     if(valStr.contains('.')) {
         // Remove tailing point and zeros:
-//        valStr.replace(QRegExp("0*$"), "");
-//        valStr.replace(QRegExp(R"(\.$)"), "");
+//        valStr.replace(QRegularExpression("0*$"), "");
+//        valStr.replace(QRegularExpression(R"(\.$)"), "");
 //        while (valStr.at(valStr.length()-1)=='0') {
 //            valStr.truncate(valStr.length()-1);
 //        }
--- librecad/src/lib/gui/rs_eventhandler.cpp.orig
+++ librecad/src/lib/gui/rs_eventhandler.cpp
@@ -26,7 +26,7 @@
 
 #include <algorithm>
 #include <cmath>
-#include <QRegExp>
+#include <QRegularExpression>
 #include <QAction>
 #include <QMouseEvent>
 #include "rs_eventhandler.h"
@@ -68,22 +68,24 @@
         }
     }
 
-    QString evaluateFraction(QString input, QRegExp rx, int index, int tailI)
+    QString evaluateFraction(QString input, const QRegularExpression &rx, int index, int tailI)
     {
         QString copy = input;
         QString tail =QString{R"(\)"} + QString::number(tailI);
 
-        int pos = 0;
-        if ((pos = rx.indexIn(copy, pos)) != -1) {
+        const QRegularExpressionMatch match = rx.match(copy);
+        if (match.hasMatch()) {
+            const int pos = match.capturedStart();
+            const int matchedLength = match.capturedLength();
             LC_ERR<<"Evaluate: "<<copy;
-            LC_ERR<<"pos="<<pos<<", rx.matchedLength()="<<rx.matchedLength();
-            QString formula = ((index != 2) ? rx.cap(2) + "+" : QString{}) + rx.cap(index) + "/" + rx.cap(index + 1);
+            LC_ERR<<"pos="<<pos<<", match length="<<matchedLength;
+            QString formula = ((index != 2) ? match.captured(2) + "+" : QString{}) + match.captured(index) + "/" + match.captured(index + 1);
             LC_ERR<<"formula="<<formula;
             QString value = QString{}.setNum(RS_Math::eval(formula), 'g', 10);
             LC_ERR<<"formula="<<formula<<": value="<<value;
             return input.left(pos)
-                    + input.mid(pos, rx.matchedLength()).replace(rx, R"( \1)" + value + tail)
-                    + evaluateFraction(input.right(input.size() - pos - rx.matchedLength()), rx, index, tailI);
+                    + input.mid(pos, matchedLength).replace(rx, R"( \1)" + value + tail)
+                    + evaluateFraction(input.right(input.size() - pos - matchedLength), rx, index, tailI);
         }
         return input;
     }
@@ -101,19 +103,20 @@
             return QString{}.setNum(value, 'g', 10);
 
         // support fraction at the end: (1'1/2) => (1 1/2')
-        QRegExp rx{R"((\D*)([\d]+)\s*(['"])([\d]+)/([\d]+)\s*$)"};
-        int pos = 0;
-        if ((pos = rx.indexIn(input, pos)) != -1) {
-            input = input.left(pos) + rx.cap(1) + rx.cap(2) + " " + rx.cap(4) + "/" + rx.cap(5) + rx.cap(3);
-        }
-        std::vector<std::tuple<QRegExp, int, int>> regexps{{
-                {QRegExp{R"((\D*)([\d]+)\s+([\d]+)/([\d]+)\s*([\D$]))"}, 3, 5},
-                {QRegExp{R"((\D*)([\d]+)\s+([\d]+)/([\d]+)\s*(['"]))"}, 3, 5},
-                {QRegExp{R"((\D*)\s*([\d]+)/([\d]+)\s*([\D$]))"}, 2, 4},
+        QRegularExpression rx{R"((\D*)([\d]+)\s*(['"])([\d]+)/([\d]+)\s*$)"};
+        const QRegularExpressionMatch match = rx.match(input);
+        if (match.hasMatch()) {
+            const int pos = match.capturedStart();
+            input = input.left(pos) + match.captured(1) + match.captured(2) + " " + match.captured(4) + "/" + match.captured(5) + match.captured(3);
+        }
+        std::vector<std::tuple<QRegularExpression, int, int>> regexps{{
+                {QRegularExpression{R"((\D*)([\d]+)\s+([\d]+)/([\d]+)\s*([\D$]))"}, 3, 5},
+                {QRegularExpression{R"((\D*)([\d]+)\s+([\d]+)/([\d]+)\s*(['"]))"}, 3, 5},
+                {QRegularExpression{R"((\D*)\s*([\d]+)/([\d]+)\s*([\D$]))"}, 2, 4},
             }};
         LC_LOG<<"input="<<input;
         for(auto& [rx, index, tailI] : regexps)
-            input = evaluateFraction(input, rx, index, tailI).replace(QRegExp(R"(\s+)"), QString{});
+            input = evaluateFraction(input, rx, index, tailI).replace(QRegularExpression(R"(\s+)"), QString{});
         LC_LOG<<"eval: "<<input;
         return input;
     }
--- librecad/src/lib/engine/rs_system.cpp.orig
+++ librecad/src/lib/engine/rs_system.cpp
@@ -25,6 +25,7 @@
 **
 **********************************************************************/
 
+#include <QRegularExpression>
 #include <QApplication>
 #include <QFileInfo>
 #include <QLocale>
@@ -687,23 +688,23 @@
     if (subDirectory == "fonts") {
         QString savedFonts = RS_SETTINGS->readEntry( "/Fonts", "");
         RS_DEBUG->print("saved fonts: %s\n", savedFonts.toStdString().c_str());
-        dirList += (RS_SETTINGS->readEntry( "/Fonts", "")).split( QRegExp("[;]"),
+        dirList += (RS_SETTINGS->readEntry( "/Fonts", "")).split( QRegularExpression("[;]"),
                                                                   option);
     }
     else if (subDirectory == "patterns") {
-        dirList += (RS_SETTINGS->readEntry( "/Patterns", "")).split( QRegExp("[;]"),
+        dirList += (RS_SETTINGS->readEntry( "/Patterns", "")).split( QRegularExpression("[;]"),
                                                                   option);
     }
     else if (subDirectory.startsWith( "scripts")) {
-        dirList += (RS_SETTINGS->readEntry( "/Scripts", "")).split( QRegExp("[;]"),
+        dirList += (RS_SETTINGS->readEntry( "/Scripts", "")).split( QRegularExpression("[;]"),
                                                                   option);
     }
     else if (subDirectory.startsWith( "library")) {
-        dirList += (RS_SETTINGS->readEntry( "/Library", "")).split( QRegExp("[;]"),
+        dirList += (RS_SETTINGS->readEntry( "/Library", "")).split( QRegularExpression("[;]"),
                                                                   option);
     }
     else if (subDirectory.startsWith( "qm")) {
-        dirList += (RS_SETTINGS->readEntry( "/Translations", "")).split( QRegExp("[;]"),
+        dirList += (RS_SETTINGS->readEntry( "/Translations", "")).split( QRegularExpression("[;]"),
                                                                   option);
     }
     RS_SETTINGS->endGroup();
@@ -765,7 +766,7 @@
     QString territory = RS_Locale::countryToString(loc.country());
 #endif
 
-    if (symb.contains( QRegExp( "^en"))) {
+    if (symb.contains( QRegularExpression( "^en"))) {
         ret = RS_Locale::languageToString( loc.language());
         if( symb.contains('_') ) {
             ret += " (" + territory + ')';
--- librecad/src/lib/engine/rs_font.cpp.orig
+++ librecad/src/lib/engine/rs_font.cpp
@@ -229,10 +229,10 @@
             QChar ch;
 
             // read unicode:
-            QRegExp regexp("[0-9A-Fa-f]{4,4}");
-            regexp.indexIn(line);
-            QString cap = regexp.cap();
-            if (!cap.isNull()) {
+            QRegularExpression regexp("[0-9A-Fa-f]{4,4}");
+            const QRegularExpressionMatch match = regexp.match(line);
+            QString cap = match.hasMatch() ? match.captured() : QString{};
+            if (match.hasMatch()) {
 				int uCode = cap.toInt(nullptr, 16);
                 ch = QChar(uCode);
             }
--- librecad/src/lib/engine/rs_blocklist.cpp.orig
+++ librecad/src/lib/engine/rs_blocklist.cpp
@@ -27,7 +27,7 @@
 #include <set>
 #include <iostream>
 #include <QString>
-#include <QRegExp>
+#include <QRegularExpression>
 #include "rs_debug.h"
 #include "rs_blocklist.h"
 #include "rs_block.h"
@@ -244,7 +244,7 @@
 		return suggestion;
 
 	QString name=suggestion;
-	QRegExp const rx(R"(-\d+$)");
+	QRegularExpression const rx(R"(-\d+$)");
 	int index=name.lastIndexOf(rx);
 	int i=-1;
 	if(index>0){
