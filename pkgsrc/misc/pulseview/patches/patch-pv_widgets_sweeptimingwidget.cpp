$NetBSD$

Port the released desktop source to the Qt 6 API.

--- pv/widgets/sweeptimingwidget.cpp.orig
+++ pv/widgets/sweeptimingwidget.cpp
@@ -54,7 +54,7 @@
 		this, SIGNAL(value_changed()));
 
 	setLayout(&layout_);
-	layout_.setMargin(0);
+	layout_.setContentsMargins(0, 0, 0, 0);
 	layout_.addWidget(&list_);
 	layout_.addWidget(&value_);
 
