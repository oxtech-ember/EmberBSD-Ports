$NetBSD$

Get the logical DPI from the primary screen on Qt 6.

--- librecad/src/lib/gui/rs_graphicview.cpp.orig
+++ librecad/src/lib/gui/rs_graphicview.cpp
@@ -29,7 +29,8 @@
 #include<cmath>
 
 #include <QApplication>
-#include <QDesktopWidget>
+#include <QGuiApplication>
+#include <QScreen>
 #include <QAction>
 #include <QMouseEvent>
 #include <QtAlgorithms>
@@ -927,7 +928,8 @@
 	if (!isPrintPreview()) {
 
 		//increase grid point size on for DPI>96
-		int dpiX = qApp->desktop()->logicalDpiX();
+		const QScreen *screen = QGuiApplication::primaryScreen();
+		int dpiX = screen ? qRound(screen->logicalDotsPerInchX()) : 96;
         const bool isHiDpi = dpiX > 96;
 		//        DEBUG_HEADER
 		//        RS_DEBUG->print(RS_Debug::D_ERROR, "dpiX=%d\n",dpiX);
