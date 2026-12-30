$NetBSD$

Find SIP definitions without importing a target Python extension on the host.

--- cmake/FindPyQt6.cmake.orig
+++ cmake/FindPyQt6.cmake
@@ -24,5 +24,10 @@
 
   SET(PYQT6_DIST_INFO CACHE PATH "Path to PyQt6 dist-info directory")
-  IF(PYQT6_DIST_INFO)
+  IF(PYQT6_MOD_DIR)
+    FILE(GLOB _pyqt6_metadata "${PYQT6_MOD_DIR}/../[Pp]y[Qq]t6-*.dist-info/METADATA")
+    IF(NOT _pyqt6_metadata)
+      MESSAGE(FATAL_ERROR "PyQt6 package metadata missing from the target")
+    ENDIF()
+  ELSEIF(PYQT6_DIST_INFO)
     SET(_pyqt6_metadata "${PYQT6_DIST_INFO}/METADATA")
   ELSE()
@@ -38,8 +43,12 @@
 
   IF(PYQT6_VERSION_STR)
-    EXECUTE_PROCESS(COMMAND ${Python_EXECUTABLE} -c "import os; import PyQt6; print(os.path.dirname(PyQt6.__file__), end='')" OUTPUT_VARIABLE PYQT6_MOD_DIR)
+    IF(NOT PYQT6_MOD_DIR)
+      EXECUTE_PROCESS(COMMAND ${Python_EXECUTABLE} -c "import os; import PyQt6; print(os.path.dirname(PyQt6.__file__), end='')" OUTPUT_VARIABLE PYQT6_MOD_DIR)
+    ENDIF()
     SET(PYQT6_SIP_DIR "${PYQT6_MOD_DIR}/bindings")
-    FIND_PROGRAM(__pyuic6 "pyuic6")
-    GET_FILENAME_COMPONENT(PYQT6_BIN_DIR ${__pyuic6} DIRECTORY)
+    FIND_PROGRAM(__pyuic6 NAMES pyuic6-${Python_VERSION_MAJOR}.${Python_VERSION_MINOR} pyuic6)
+    IF(__pyuic6)
+      GET_FILENAME_COMPONENT(PYQT6_BIN_DIR ${__pyuic6} DIRECTORY)
+    ENDIF()
 
     SET(PYQT6_FOUND TRUE)
