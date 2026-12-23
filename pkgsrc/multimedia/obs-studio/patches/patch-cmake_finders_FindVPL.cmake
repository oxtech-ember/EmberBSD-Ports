$NetBSD$

Use the target BSD libraries and platform sources on NetBSD.

--- cmake/finders/FindVPL.cmake.orig
+++ cmake/finders/FindVPL.cmake
@@ -98,5 +98,5 @@
 if(CMAKE_HOST_SYSTEM_NAME MATCHES "Darwin|Windows")
   set(VPL_ERROR_REASON "Ensure that obs-deps is provided as part of CMAKE_PREFIX_PATH.")
-elseif(CMAKE_HOST_SYSTEM_NAME MATCHES "Linux|FreeBSD")
+elseif(CMAKE_SYSTEM_NAME MATCHES "Linux|FreeBSD|NetBSD")
   set(VPL_ERROR_REASON "Ensure VPL headers are available in local library paths.")
 endif()
