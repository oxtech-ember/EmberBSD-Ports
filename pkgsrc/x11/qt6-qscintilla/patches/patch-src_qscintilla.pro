$NetBSD$

Install the qmake feature into the target Qt tree during cross builds.

--- src/qscintilla.pro.orig	2024-03-24 12:44:57.000000000 +0000
+++ src/qscintilla.pro
@@ -85,7 +85,7 @@
 qsci.files = ../qsci
 INSTALLS += qsci

-features.path = $$[QT_HOST_DATA]/mkspecs/features
+features.path = $$[QT_INSTALL_ARCHDATA]/mkspecs/features
 CONFIG(staticlib) {
     features.files = $$PWD/features_staticlib/qscintilla2.prf
 } else {
