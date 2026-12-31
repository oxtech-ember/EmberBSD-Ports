$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/views/trace/view.cpp.orig
+++ pv/views/trace/view.cpp
@@ -1496,7 +1496,7 @@
 
 	QMenu *menu = r->create_view_context_menu(this, pos);
 	if (menu)
-		menu->popup(event->globalPos());
+		menu->popup(event->globalPosition().toPoint());
 }
 
 void View::resizeEvent(QResizeEvent* event)
