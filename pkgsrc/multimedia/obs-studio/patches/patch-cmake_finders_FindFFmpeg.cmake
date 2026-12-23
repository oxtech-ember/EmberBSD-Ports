$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindFFmpeg.cmake.orig
+++ cmake/finders/FindFFmpeg.cmake
@@ -251,5 +251,5 @@
       set_property(TARGET FFmpeg::${component} PROPERTY IMPORTED_SONAME "${_output}")
     endif()
-  elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+  elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
     execute_process(
       COMMAND sh -c "objdump -p '${FFmpeg_${component}_LIBRARY}' | grep SONAME"
@@ -303,5 +303,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(FFmpeg_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(FFmpeg_ERROR_REASON "Ensure that required FFmpeg libraries are installed on the system.")
 endif()
