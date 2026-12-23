$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindLibrnnoise.cmake.orig
+++ cmake/finders/FindLibrnnoise.cmake
@@ -56,5 +56,5 @@
       set_property(TARGET Librnnoise::Librnnoise PROPERTY IMPORTED_SONAME "${_output}")
     endif()
-  elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+  elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
     execute_process(
       COMMAND sh -c "objdump -p '${Librnnoise_LIBRARY}' | grep SONAME"
@@ -100,5 +100,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(Librnnoise_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(Librnnoise_ERROR_REASON "Ensure librnnoise libraries are available in local libary paths.")
 endif()
