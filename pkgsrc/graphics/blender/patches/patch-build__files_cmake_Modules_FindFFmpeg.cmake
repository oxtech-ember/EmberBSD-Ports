$NetBSD$

Look for the headers and libraries in the versioned FFmpeg 9 directories.
Origin: EmberBSD (AI-assisted).

--- build_files/cmake/Modules/FindFFmpeg.cmake.orig
+++ build_files/cmake/Modules/FindFFmpeg.cmake
@@ -25,4 +25,5 @@
 set(_ffmpeg_SEARCH_DIRS
   ${FFMPEG_ROOT_DIR}
+  ${CMAKE_INSTALL_PREFIX}
   /opt/lib/ffmpeg
 )
@@ -49,4 +50,5 @@
     include
     # Used by `ffmpeg-devel` on Fedora (see #147952).
+    include/ffmpeg9
     include/ffmpeg
 )
@@ -61,5 +63,5 @@
       ${_ffmpeg_SEARCH_DIRS}
     PATH_SUFFIXES
-      lib64 lib
+      lib/ffmpeg9 lib64 lib
   )
   if(NOT FFMPEG_${_upper_COMPONENT}_LIBRARY)
