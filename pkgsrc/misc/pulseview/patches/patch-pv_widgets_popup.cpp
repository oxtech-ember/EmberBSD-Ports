$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/widgets/popup.cpp.orig
+++ pv/widgets/popup.cpp
@@ -21,7 +21,7 @@
 #include <cassert>
 
 #include <QApplication>
-#include <QDesktopWidget>
+#include <QGuiApplication>
 #include <QLineEdit>
 #include <QScrollBar>
 #include <QStyle>
@@ -252,8 +252,7 @@
 {
 	QPoint o;
 
-	const QRect screen_rect = QApplication::desktop()->availableGeometry(
-		QApplication::desktop()->screenNumber(point_));
+	const QRect screen_rect = QGuiApplication::screenAt(point_)->availableGeometry();
 
 	if (pos_ == Right || pos_ == Left)
 		o.ry() = -height() / 2;
