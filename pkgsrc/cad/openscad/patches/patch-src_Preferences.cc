$NetBSD$

Use the Qt 6 action group and regular expression validator.
Origin: EmberBSD (AI-assisted).

--- src/Preferences.cc.orig
+++ src/Preferences.cc
@@ -27,5 +27,8 @@
 #include "Preferences.h"

+#include <QActionGroup>
 #include <QMessageBox>
+#include <QRegularExpression>
+#include <QRegularExpressionValidator>
 #include <QFontDatabase>
 #include <QKeyEvent>
@@ -194,5 +197,5 @@
 	QValidator *memvalidator = new QIntValidator(1,absolute_max,this);
 	QValidator *validator = new QIntValidator(this);
-	QValidator *validator1 = new QRegExpValidator(QRegExp("[1-9][0-9]{0,1}"), this); // range between 1-99 both inclusive
+	QValidator *validator1 = new QRegularExpressionValidator(QRegularExpression("[1-9][0-9]{0,1}"), this); // range between 1-99 both inclusive
 #ifdef ENABLE_CGAL
 	this->cgalCacheSizeMBEdit->setValidator(memvalidator);
