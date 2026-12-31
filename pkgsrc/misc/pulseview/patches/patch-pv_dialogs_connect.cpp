$NetBSD$

Qt 6 compatibility fixes for the released source.

--- pv/dialogs/connect.cpp.orig
+++ pv/dialogs/connect.cpp
@@ -188,7 +188,7 @@
 		if (supported_device)
 			drivers_.addItem(QString("%1 (%2)").arg(
 				driver->long_name().c_str(), name.c_str()),
-				qVariantFromValue(driver));
+				QVariant::fromValue(driver));
 	}
 }
 
@@ -276,7 +276,7 @@
 		text += QString(" with %1 channels").arg(device->device()->channels().size());
 
 		QListWidgetItem *const item = new QListWidgetItem(text, &device_list_);
-		item->setData(Qt::UserRole, qVariantFromValue(device));
+		item->setData(Qt::UserRole, QVariant::fromValue(device));
 		device_list_.addItem(item);
 	}
 
