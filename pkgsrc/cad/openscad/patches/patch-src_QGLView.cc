$NetBSD$

Use the Qt 6 local wheel position for cursor zoom.
Origin: EmberBSD (AI-assisted).

--- src/QGLView.cc.orig
+++ src/QGLView.cc
@@ -323,5 +323,5 @@
 void QGLView::wheelEvent(QWheelEvent *event)
 {
-	const auto pos = event->pos();
+	const auto pos = event->position().toPoint();
 	const int v = event->angleDelta().y();
 	if (this->mouseCentricZoom) {
