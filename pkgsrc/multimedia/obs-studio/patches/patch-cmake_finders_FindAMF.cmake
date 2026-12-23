$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindAMF.cmake.orig
+++ cmake/finders/FindAMF.cmake
@@ -60,5 +60,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(AMF_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(AMF_ERROR_REASON "Ensure AMF headers are available in local library paths.")
 endif()
