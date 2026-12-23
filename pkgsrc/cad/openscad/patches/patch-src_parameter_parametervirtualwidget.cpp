$NetBSD$

Use Qt 6 regular expressions for parameter labels.
Origin: EmberBSD (AI-assisted).

--- src/parameter/parametervirtualwidget.cpp.orig
+++ src/parameter/parametervirtualwidget.cpp
@@ -1,3 +1,4 @@
 #include "parametervirtualwidget.h"
+#include <QRegularExpression>


@@ -39,5 +40,5 @@
 void ParameterVirtualWidget::setName(QString name) {
 	this->labelDescription->hide();
-	name.replace(QRegExp("([_]+)"), " ");
+	name.replace(QRegularExpression("([_]+)"), " ");
 	this->labelParameter->setText(name);
 	this->labelInline->setText("");
