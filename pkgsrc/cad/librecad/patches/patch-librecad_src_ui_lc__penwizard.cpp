$NetBSD$

Use the Qt 6 layout and input event APIs.

--- librecad/src/ui/lc_penwizard.cpp.orig
+++ librecad/src/ui/lc_penwizard.cpp
@@ -43,7 +43,7 @@
     auto layout = new QVBoxLayout;
     frame->setLayout(layout);
 
-    layout->setMargin(0);
+    layout->setContentsMargins(0, 0, 0, 0);
     layout->addWidget(color_wiz);
 
     setWidget(frame);
