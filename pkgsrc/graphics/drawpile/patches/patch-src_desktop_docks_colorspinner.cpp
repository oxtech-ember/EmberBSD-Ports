$NetBSD$

Handle alignment in the layout without relying on private ColorWheel methods.

--- src/desktop/docks/colorspinner.cpp
+++ src/desktop/docks/colorspinner.cpp
@@ -68,6 +68,8 @@
 	QAction *directionDescendingAction = nullptr;
 	QAction *alignTopAction = nullptr;
 	QAction *alignCenterAction = nullptr;
+	QVBoxLayout *wheelLayout = nullptr;
+	bool alignTop = false;
 	QAction *previewAction = nullptr;
 	QAction *showColorShadesAction = nullptr;
 	QAction *configureColorShadesAction = nullptr;
@@ -308,7 +310,8 @@
 	d->colorwheel->setMinimumSize(64, 64);
 	d->colorwheel->setContextMenuPolicy(Qt::CustomContextMenu);
 	utils::setWidgetLongPressEnabled(d->colorwheel, false);
-	layout->addWidget(d->colorwheel, 1);
+	d->wheelLayout = layout;
+	layout->addWidget(d->colorwheel, 0, Qt::AlignVCenter);
 
 	setWidget(widget);
 
@@ -356,7 +359,7 @@
 		d->popup->showPopup(
 			this, isFloating() ? nullptr : parentWidget(),
 			mapFromGlobal(d->colorwheel->mapToGlobal(QPoint(0, 0))).y(),
-			!d->colorwheel->alignTop());
+			!d->alignTop);
 	}
 }
 
@@ -459,12 +462,13 @@
 void ColorSpinnerDock::setAlign(int align)
 {
 	QScopedValueRollback<bool> guard(d->updating, true);
-	if(align & int(Qt::AlignTop)) {
+	d->alignTop = align & int(Qt::AlignTop);
+	d->wheelLayout->setAlignment(
+		d->colorwheel, d->alignTop ? Qt::AlignTop : Qt::AlignVCenter);
+	if(d->alignTop) {
 		d->alignTopAction->setChecked(true);
-		d->colorwheel->setAlignTop(true);
 	} else {
 		d->alignCenterAction->setChecked(true);
-		d->colorwheel->setAlignTop(false);
 	}
 }
 
