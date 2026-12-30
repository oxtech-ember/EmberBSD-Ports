$NetBSD$

Use the Qt 6 layout and input event APIs.

--- librecad/src/ui/qg_graphicview.h.orig
+++ librecad/src/ui/qg_graphicview.h
@@ -116,7 +116,7 @@
 	void mouseMoveEvent(QMouseEvent* e) override;
 	void tabletEvent(QTabletEvent* e) override;
 	void leaveEvent(QEvent*) override;
-	void enterEvent(QEvent*) override;
+	void enterEvent(QEnterEvent*) override;
 	void focusInEvent(QFocusEvent*) override;
 	void focusOutEvent(QFocusEvent*) override;
 	void wheelEvent(QWheelEvent* e) override;
