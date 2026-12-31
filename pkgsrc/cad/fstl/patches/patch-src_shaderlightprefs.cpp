$NetBSD$

Use explicit Qt 6 types, widget headers and contiguous storage.

--- src/shaderlightprefs.cpp.orig
+++ src/shaderlightprefs.cpp
@@ -2,4 +2,14 @@
 #include "canvas.h"
 #include <QColorDialog>
+#include <QApplication>
+#include <QComboBox>
+#include <QDoubleValidator>
+#include <QGridLayout>
+#include <QHBoxLayout>
+#include <QLabel>
+#include <QLineEdit>
+#include <QPushButton>
+#include <QSettings>
+#include <QVBoxLayout>
 
 const QString ShaderLightPrefs::PREFS_GEOM = "shaderPrefsGeometry";
