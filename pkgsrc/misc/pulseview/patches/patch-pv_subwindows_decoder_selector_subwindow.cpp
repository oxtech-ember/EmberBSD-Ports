$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/subwindows/decoder_selector/subwindow.cpp.orig
+++ pv/subwindows/decoder_selector/subwindow.cpp
@@ -185,7 +185,7 @@
 int SubWindow::minimum_width() const
 {
 	QFontMetrics m(info_label_body_->font());
-	const int label_width = m.width(QString(tr(initial_notice)));
+	const int label_width = m.horizontalAdvance(QString(tr(initial_notice)));
 
 	return label_width + min_width_margin;
 }
