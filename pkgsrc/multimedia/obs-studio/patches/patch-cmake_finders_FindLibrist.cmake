$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindLibrist.cmake.orig
+++ cmake/finders/FindLibrist.cmake
@@ -56,5 +56,5 @@
       set_property(TARGET Librist::Librist PROPERTY IMPORTED_SONAME "${_output}")
     endif()
-  elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+  elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
     execute_process(
       COMMAND sh -c "objdump -p '${Librist_LIBRARY}' | grep SONAME"
@@ -106,5 +106,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(Librist_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(Librist_ERROR_REASON "Ensure librist libraries are available in local library paths.")
 endif()
