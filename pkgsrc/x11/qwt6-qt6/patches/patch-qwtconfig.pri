$NetBSD$

Use target install paths and skip examples and tests outside the package.

--- qwtconfig.pri.orig
+++ qwtconfig.pri
@@ -20,6 +20,6 @@
 
 unix {
-    QWT_INSTALL_PREFIX    = /usr/local/qwt-$$QWT_VERSION
-    # QWT_INSTALL_PREFIX = /usr/local/qwt-$$QWT_VERSION-qt-$$QT_VERSION
+    QWT_INSTALL_PREFIX    = $$(PREFIX)/qwt-$$QWT_VERSION-qt6
+    # QWT_INSTALL_PREFIX = $$(PREFIX)/qwt-$$QWT_VERSION-qt6-qt-$$QT_VERSION
 }
 
@@ -43,5 +43,5 @@
 ######################################################################
 
-QWT_INSTALL_PLUGINS   = $${QWT_INSTALL_PREFIX}/plugins/designer
+#QWT_INSTALL_PLUGINS   = $${QWT_INSTALL_PREFIX}/plugins/designer
 
 # linux distributors often organize the Qt installation
@@ -50,5 +50,5 @@
 # search paths of the designer - not the Qt creator
 
-#QWT_INSTALL_PLUGINS   = $$[QT_INSTALL_PREFIX]/plugins/designer
+QWT_INSTALL_PLUGINS   = $$[QT_INSTALL_PLUGINS/raw]/designer
 
 ######################################################################
@@ -138,5 +138,4 @@
 ######################################################################
 
-QWT_CONFIG     += QwtExamples
 
 ######################################################################
@@ -149,5 +148,4 @@
 ######################################################################
 
-QWT_CONFIG     += QwtPlayground
 
 ######################################################################
@@ -156,5 +154,4 @@
 ######################################################################
 
-QWT_CONFIG     += QwtTests
 
 ######################################################################
