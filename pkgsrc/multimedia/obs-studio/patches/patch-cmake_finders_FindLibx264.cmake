$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindLibx264.cmake.orig
+++ cmake/finders/FindLibx264.cmake
@@ -56,5 +56,5 @@
       set_property(TARGET Libx264::Libx264 PROPERTY IMPORTED_SONAME "${_output}")
     endif()
-  elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+  elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
     execute_process(
       COMMAND sh -c "objdump -p '${Libx264_LIBRARY}' | grep SONAME"
@@ -131,5 +131,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(Libx264_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(Libx264_ERROR_REASON "Ensure that x264 is installed on the system.")
 endif()
