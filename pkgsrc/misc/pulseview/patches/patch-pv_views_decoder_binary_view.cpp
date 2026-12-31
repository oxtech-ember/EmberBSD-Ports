$NetBSD$

Qt 6 compatibility fixes for the released source.

--- pv/views/decoder_binary/view.cpp.orig
+++ pv/views/decoder_binary/view.cpp
@@ -90,7 +90,7 @@
 	toolbar->addWidget(save_button_);
 
 	// Add format types
-	format_selector_->addItem(tr("Hexdump"), qVariantFromValue(QString("text/hexdump")));
+	format_selector_->addItem(tr("Hexdump"), QVariant::fromValue(QString("text/hexdump")));
 
 	// Add widget stack
 	root_layout->addWidget(stacked_widget_);
@@ -120,7 +120,7 @@
 
 	for (int i = 0; i < SaveTypeCount; i++) {
 		QAction *const action =	save_menu->addAction(tr(SaveTypeNames[i]));
-		action->setData(qVariantFromValue(i));
+		action->setData(QVariant::fromValue(i));
 	}
 
 	save_button_->setMenu(save_menu);
@@ -319,10 +319,10 @@
 		while (offset < selection.second) {
 			size_t end = std::min((uint64_t)(selection.second), offset + n);
 			offset = hex_view_->create_hex_line(offset, end, &s, with_offset, with_ascii);
-			out_stream << s << endl;
-		}
-
-		out_stream << endl;
+			out_stream << s << Qt::endl;
+		}
+
+		out_stream << Qt::endl;
 
 		if (out_stream.status() != QTextStream::Ok) {
 			QMessageBox msg(parent_);
