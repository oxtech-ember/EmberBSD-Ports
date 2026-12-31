$NetBSD$

Qt 6 compatibility fixes for the released source.

--- pv/widgets/exportmenu.cpp.orig
+++ pv/widgets/exportmenu.cpp
@@ -70,7 +70,7 @@
 		assert(f.second);
 		QAction *const action =	addAction(tr("Export %1...")
 			.arg(QString::fromStdString(f.second->description())));
-		action->setData(qVariantFromValue((void*)f.second.get()));
+		action->setData(QVariant::fromValue((void*)f.second.get()));
 		mapper_.setMapping(action, action);
 		connect(action, SIGNAL(triggered()), &mapper_, SLOT(map()));
 	}
