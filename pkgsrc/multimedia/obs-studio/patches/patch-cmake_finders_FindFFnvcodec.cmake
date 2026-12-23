$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindFFnvcodec.cmake.orig
+++ cmake/finders/FindFFnvcodec.cmake
@@ -71,5 +71,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(FFnvcodec_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(FFnvcodec_ERROR_REASON "Ensure FFnvcodec headers are available in local include paths.")
 endif()
