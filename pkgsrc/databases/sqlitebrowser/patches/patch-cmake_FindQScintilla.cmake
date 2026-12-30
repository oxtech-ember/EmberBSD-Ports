$NetBSD$

Find QScintilla built against the selected Qt 6 installation.

--- cmake/FindQScintilla.cmake.orig
+++ cmake/FindQScintilla.cmake
@@ -45,20 +45,21 @@
 # When using pkg-config, paths may contain odd slash placement. Each
 # include directory is pre-processed here. Resultant list variable
 # then used for search hinting. Depends on successful find_package(Qt5).
-set(Qt5QScintillaHintDirs)
+set(Qt6QScintillaHintDirs)
 if(UNIX)
-    foreach(item ${Qt5Widgets_INCLUDE_DIRS})
+    foreach(item ${Qt6Widgets_INCLUDE_DIRS})
         # remove slash at end of line
         STRING(REGEX REPLACE "\\/$" "" item ${item})
         # replace double slashes is single slashes
         STRING(REGEX REPLACE "\\/\\/" "/" item ${item})
-        list(APPEND Qt5QScintillaHintDirs "${item}/Qsci")
+        list(APPEND Qt6QScintillaHintDirs "${item}/Qsci")
     endforeach()
 endif()
 find_path ( QSCINTILLA_INCLUDE_DIR qsciscintilla.h
   HINTS /usr/local/include/Qsci
         /usr/local/opt/qscintilla2/include/Qsci
-        ${Qt5QScintillaHintDirs}
+        ${Qt6QScintillaHintDirs}
+  PATH_SUFFIXES Qsci
 )
 
 set ( QSCINTILLA_INCLUDE_DIRS ${QSCINTILLA_INCLUDE_DIR} )
@@ -92,7 +93,7 @@
 endif ()
 
 find_library ( QSCINTILLA_LIBRARY
-  NAMES qscintilla2 qscintilla2_qt5
+  NAMES qscintilla2_qt6
   HINTS /usr/local/lib /usr/local/opt/qscintilla2/lib
 )
 
