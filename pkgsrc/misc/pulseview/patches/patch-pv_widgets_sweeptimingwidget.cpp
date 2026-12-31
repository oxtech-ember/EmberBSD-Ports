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
 
@@ -95,7 +95,7 @@
 	list_.clear();
 	for (size_t i = 0; i < count; i++) {
 		char *const s = sr_si_string_u64(vals[i], suffix_);
-		list_.addItem(QString::fromUtf8(s), qVariantFromValue(vals[i]));
+		list_.addItem(QString::fromUtf8(s), QVariant::fromValue(vals[i]));
 		g_free(s);
 	}
 
