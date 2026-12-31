$NetBSD$

Read the target wheel metadata without importing its native extension.

--- cmake/FindQsci.cmake.orig
+++ cmake/FindQsci.cmake
@@ -24,6 +24,8 @@
   SET(QSCI_DIST_INFO CACHE PATH "Path to QScintilla dist-info directory")
   IF(QSCI_DIST_INFO)
     SET(_qsci_metadata "${QSCI_DIST_INFO}/METADATA")
+  ELSEIF(PYQT6_MOD_DIR)
+    FILE(GLOB _qsci_metadata "${PYQT6_MOD_DIR}/../pyqt6_qscintilla-*.dist-info/METADATA")
   ELSE()
     FILE(GLOB _qsci_metadata "${Python_SITEARCH}/QScintilla*.dist-info/METADATA")
   ENDIF()
