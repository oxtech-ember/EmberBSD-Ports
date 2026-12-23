$NetBSD$

Use the Qt 6 text advance for the preview.
Origin: EmberBSD (AI-assisted).

--- src/FontListTableView.cc.orig
+++ src/FontListTableView.cc
@@ -49,5 +49,5 @@

 	QFontMetrics fm(font());
-	QRect rect(0, 0, fm.width(text) + 8, fm.height() + 8);
+	QRect rect(0, 0, fm.horizontalAdvance(text) + 8, fm.height() + 8);
 	QPixmap pixmap(rect.width(), rect.height());
 	pixmap.fill({240, 240, 240, 160});
