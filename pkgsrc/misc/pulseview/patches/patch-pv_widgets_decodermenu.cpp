$NetBSD$

Qt 6 compatibility fixes for the released source.

--- pv/widgets/decodermenu.cpp.orig
+++ pv/widgets/decodermenu.cpp
@@ -51,7 +51,7 @@
 		}
 
 		QAction *const action = addAction(QString::fromUtf8(d->name));
-		action->setData(qVariantFromValue(l->data));
+		action->setData(QVariant::fromValue(l->data));
 		mapper_.setMapping(action, action);
 		connect(action, SIGNAL(triggered()), &mapper_, SLOT(map()));
 	}
