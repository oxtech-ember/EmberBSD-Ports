$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/Findjansson.cmake.orig
+++ cmake/finders/Findjansson.cmake
@@ -56,5 +56,5 @@
       set_property(TARGET jansson::jansson PROPERTY IMPORTED_SONAME "${_output}")
     endif()
-  elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+  elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
     execute_process(
       COMMAND sh -c "objdump -p '${jansson_LIBRARY}' | grep SONAME"
@@ -104,5 +104,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(jansson_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(jansson_ERROR_REASON "Ensure that jansson is installed on the system.")
 endif()
