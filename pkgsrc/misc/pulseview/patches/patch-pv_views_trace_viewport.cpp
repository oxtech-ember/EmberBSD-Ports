$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/views/trace/viewport.cpp.orig
+++ pv/views/trace/viewport.cpp
@@ -32,6 +32,7 @@
 #include <QMouseEvent>
 #include <QScreen>
 #include <QWindow>
+#include <QInputDevice>
 
 #include <QDebug>
 
@@ -116,7 +117,7 @@
 		pinch_zoom_active_ = false;
 		return false;
 	}
-	if (event->device()->type() == QTouchDevice::TouchPad) {
+	if (event->device()->type() == QInputDevice::DeviceType::TouchPad) {
 		return false;
 	}
 
@@ -211,20 +212,20 @@
 {
 	assert(event);
 
-	if (event->orientation() == Qt::Vertical) {
+	if (event->angleDelta().y() != 0) {
 		if (event->modifiers() & Qt::ControlModifier) {
 			// Vertical scrolling with the control key pressed
 			// is intrepretted as vertical scrolling
 			view_.set_v_offset(-view_.owner_visual_v_offset() -
-				(event->delta() * height()) / (8 * 120));
+				(event->angleDelta().y() * height()) / (8 * 120));
 		} else {
 			// Vertical scrolling is interpreted as zooming in/out
-			view_.zoom(event->delta() / 120.0, event->x());
+			view_.zoom(event->angleDelta().y() / 120.0, event->position().x());
 		}
-	} else if (event->orientation() == Qt::Horizontal) {
+	} else if (event->angleDelta().x() != 0) {
 		// Horizontal scrolling is interpreted as moving left/right
 		view_.set_scale_offset(view_.scale(),
-			event->delta() * view_.scale() + view_.offset());
+			event->angleDelta().x() * view_.scale() + view_.offset());
 	}
 }
 
