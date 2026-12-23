$NetBSD$

Measure progress with the Qt 6 elapsed timer.
Origin: EmberBSD (AI-assisted).

--- src/ProgressWidget.h.orig
+++ src/ProgressWidget.h
@@ -3,5 +3,5 @@
 #include "qtgettext.h"
 #include "ui_ProgressWidget.h"
-#include <QTime>
+#include <QElapsedTimer>

 class ProgressWidget : public QWidget, public Ui::ProgressWidget
@@ -26,4 +26,4 @@
 private:
 	bool wascanceled;
-	QTime starttime;
+	QElapsedTimer starttime;
 };
