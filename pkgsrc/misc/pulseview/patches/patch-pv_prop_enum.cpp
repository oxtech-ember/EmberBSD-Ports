$NetBSD$

Qt 6 compatibility fixes for the released source.

--- pv/prop/enum.cpp.orig
+++ pv/prop/enum.cpp
@@ -153,7 +153,7 @@
 		selector_ = new QComboBox(parent);
 		for (unsigned int i = 0; i < values_.size(); i++) {
 			const pair<Glib::VariantBase, QString> &v = values_[i];
-			selector_->addItem(v.second, qVariantFromValue(v.first));
+			selector_->addItem(v.second, QVariant::fromValue(v.first));
 		}
 
 		update_widget();
