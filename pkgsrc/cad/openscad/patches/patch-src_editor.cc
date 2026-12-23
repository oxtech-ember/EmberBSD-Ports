$NetBSD$

Use the Qt 6 wheel angle in the editor.
Origin: EmberBSD (AI-assisted).

--- src/editor.cc.orig
+++ src/editor.cc
@@ -8,6 +8,6 @@
 	bool wheelzoom_enabled = Preferences::inst()->getValue("editor/ctrlmousewheelzoom").toBool();
 	if ((event->modifiers() == Qt::ControlModifier) && wheelzoom_enabled) {
-		if (event->delta() > 0) zoomIn();
-		else if (event->delta() < 0) zoomOut();
+		if (event->angleDelta().y() > 0) zoomIn();
+		else if (event->angleDelta().y() < 0) zoomOut();
 	} else {
 		QWidget::wheelEvent(event);
