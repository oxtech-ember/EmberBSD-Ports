$NetBSD: patch-librecad_src_main_qc__applicationwindow.cpp,v 1.2 2019/10/26 12:23:01 kamil Exp $

ignore files in the plugins directory that do not contain a platform plugin suffix
Use Qt 6 page size identifiers for the printer and PDF paths.

--- librecad/src/main/qc_applicationwindow.cpp.orig
+++ librecad/src/main/qc_applicationwindow.cpp
@@ -45,8 +45,9 @@
 #include <QPluginLoader>
 #include <QPointer>
 #include <QPrinter>
+#include <QPushButton>
 #include <QPrintDialog>
-#include <QRegExp>
+#include <QRegularExpression>
 #include <QResizeEvent>
 #include <QScreen>
 #include <QScopedValueRollback>
@@ -1388,7 +1389,11 @@
             if (!fileName.contains(".dylib"))
                 continue;
             #endif
-#if (defined (_WIN32) || defined (_WIN32) || defined (_WIN64))
+#if defined(Q_OS_UNIX) && !defined(Q_OS_MAC)
+            if (!fileName.contains(".so"))
+                continue;
+#endif
+#if (defined (_WIN32) || defined (_WIN64))
             if (!fileName.contains(".dll"))
                 continue;
 #endif
@@ -2972,7 +2977,7 @@
             QString format = "";
             int i = filter.indexOf("(*.");
             if (i!=-1) {
-                int i2 = filter.indexOf(QRegExp("[) ]"), i);
+                int i2 = filter.indexOf(QRegularExpression("[) ]"), i);
                 format = filter.mid(i+3, i2-(i+3));
                 format = format.toUpper();
             }
@@ -3228,7 +3233,7 @@
 
     bool landscape = false;
     RS2::PaperFormat pf = graphic->getPaperFormat(&landscape);
-    QPrinter::PageSize paperSizeName = LC_Printing::rsToQtPaperFormat(pf);
+    QPageSize::PageSizeId paperSizeName = LC_Printing::rsToQtPaperFormat(pf);
     RS_Vector paperSize = graphic->getPaperSize();
     // margins in mm
     // QMarginsF is (left, top, right, bottom)
