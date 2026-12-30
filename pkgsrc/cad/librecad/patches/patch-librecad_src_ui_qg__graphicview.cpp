$NetBSD$

Use the Qt 6 layout and input event APIs.

--- librecad/src/ui/qg_graphicview.cpp.orig
+++ librecad/src/ui/qg_graphicview.cpp
@@ -694,18 +694,7 @@
     const QPoint pos = e->pos();
 #endif
 
-    // ------------------------------------------------------------------
-    // Device type (API changed between Qt < 5.15 and >= 5.15)
-    // ------------------------------------------------------------------
-#if QT_VERSION >= QT_VERSION_CHECK(5, 15, 0)
-    auto deviceType = e->deviceType();
-#else
-    auto deviceType = e->device();
-#endif
-
-    switch (deviceType) {
-    // --------------------- Eraser (XFreeEraser) ---------------------
-    case QTabletEvent::XFreeEraser:
+    if (e->pointerType() == QPointingDevice::PointerType::Eraser) {
         if (e->type() == QEvent::TabletRelease && container != nullptr) {
             RS_ActionSelectSingle* a =
                 new RS_ActionSelectSingle(*container, *this);
@@ -721,11 +710,8 @@
                 setCurrentAction(new RS_ActionModifyDelete(*container, *this));
             }
         }
-        break;
-
-    // --------------------- Normal stylus / puck ---------------------
-    case QTabletEvent::Stylus:
-    case QTabletEvent::Puck:
+    } else if (e->deviceType() == QInputDevice::DeviceType::Stylus ||
+               e->deviceType() == QInputDevice::DeviceType::Puck) {
         if (e->type() == QEvent::TabletPress) {
             QMouseEvent ev(QEvent::MouseButtonPress, pos,
                            Qt::LeftButton, Qt::LeftButton, Qt::NoModifier);
@@ -741,10 +727,6 @@
                            Qt::NoButton, Qt::NoButton, Qt::NoModifier);
             mouseMoveEvent(&ev);
         }
-        break;
-
-    default:
-        break;
     }
 
     e->accept();   // ← MUST be called for every handled tablet event
@@ -758,7 +740,7 @@
     QWidget::leaveEvent(e);
 }
 
-void QG_GraphicView::enterEvent(QEvent* e) {
+void QG_GraphicView::enterEvent(QEnterEvent* e) {
     eventHandler->mouseEnterEvent();
     QWidget::enterEvent(e);
 }
@@ -1295,7 +1277,7 @@
 
     setOffset(50, 50);
 
-    layout->setMargin(0);
+    layout->setContentsMargins(0, 0, 0, 0);
     layout->setSpacing(0);
     layout->setColumnStretch(0, 1);
     layout->setColumnStretch(1, 0);
