$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/views/trace/header.cpp.orig
+++ pv/views/trace/header.cpp
@@ -142,7 +142,7 @@
 		menu->addAction(group);
 	}
 
-	menu->popup(event->globalPos());
+	menu->popup(event->globalPosition().toPoint());
 }
 
 void Header::keyPressEvent(QKeyEvent *event)
