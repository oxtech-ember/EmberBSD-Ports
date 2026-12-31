$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/views/trace/marginwidget.cpp.orig
+++ pv/views/trace/marginwidget.cpp
@@ -65,7 +65,7 @@
 	QMenu *menu = r->create_header_context_menu(this);
 	if (menu) {
 		event->setAccepted(true);
-		menu->popup(event->globalPos());
+		menu->popup(event->globalPosition().toPoint());
 	}
 }
 
